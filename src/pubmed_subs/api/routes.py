"""API 라우터 정의

웹 UI와 API 엔드포인트를 정의합니다.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from pubmed_subs.config import get_settings
from pubmed_subs.models.database import get_db
from pubmed_subs.models.subscription import Article, SearchHistory, Subscription
from pubmed_subs.services.ollama_service import OllamaService
from pubmed_subs.services.pubmed_service import PubMedService
from pubmed_subs.services.scheduler_service import SchedulerService


@dataclass
class EmailArticle:
    """이메일 발송용 논문 데이터 클래스 (DB 저장 없이 사용)"""

    pmid: str
    title: str
    authors: str
    journal: str
    pub_date: str
    abstract_en: str | None
    abstract_ko: str | None
    doi: str | None
    url: str

    @property
    def pubmed_url(self) -> str:
        """PubMed URL 반환 (EmailService 호환용)"""
        return self.url


router = APIRouter()
templates = Jinja2Templates(directory="src/pubmed_subs/templates")

# SPEC-UI-ENTERPRISE-001: M2-07 Footer context
# 현재 연도와 최근 릴리스 날짜를 Jinja2 글로벌로 설정
templates.env.globals["release_year"] = datetime.now().year
templates.env.globals["release_date"] = "2026-01-14"  # 최신 릴리스 날짜


def wants_json_response(request: Request) -> bool:
    """Accept 헤더를 확인하여 JSON 응답 여부를 결정합니다."""
    accept_header = request.headers.get("accept", "")
    return "application/json" in accept_header


# 서비스 인스턴스
ollama_service = OllamaService()
pubmed_service = PubMedService()
scheduler_service = SchedulerService()

# 검색 결과 세션 캐시 (SPEC-OUTPUT-FORMAT-001: HTML 다운로드용)
# key: session_id, value: dict(articles, query, timestamp)
_search_result_cache: dict[str, dict] = {}


@router.get("/", response_class=HTMLResponse)
async def index(request: Request, db: AsyncSession = Depends(get_db)):
    """메인 페이지 - 구독 목록과 검색 폼"""
    # 구독 목록 조회
    result = await db.execute(select(Subscription).order_by(Subscription.created_at.desc()))
    subscriptions = result.scalars().all()

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "subscriptions": subscriptions,
        },
    )


@router.post("/generate-query")
async def generate_query(
    request: Request,
    natural_query: str = Form(...),
):
    """자연어를 PubMed 쿼리로 변환"""
    try:
        result = await ollama_service.generate_pubmed_query(natural_query)
        return {
            "success": True,
            "pubmed_query": result.pubmed_query,
            "explanation": result.explanation,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"쿼리 생성 실패: {str(e)}") from e


@router.post("/preview-search")
async def preview_search(
    pubmed_query: str = Form(...),
):
    """검색 결과 미리보기 (논문 수)"""
    try:
        count = await pubmed_service.get_article_count(pubmed_query)
        return {
            "success": True,
            "count": count,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"검색 실패: {str(e)}") from e


@router.post("/search-once")
async def search_once(
    pubmed_query: str = Form(...),
):
    """즉시 검색 실행 (구독 생성 없이)

    SPEC-RUNNOW-FIX-001: 구독을 생성하지 않고 검색만 수행합니다.
    검색 결과는 DB에 저장되지 않으며, AI 번역과 함께 반환됩니다.
    SPEC-OUTPUT-FORMAT-001: 결과를 세션에 캐시하여 HTML 다운로드 지원.
    """
    import uuid

    try:
        # PubMed 검색 (설정값 사용: 기본 50개)
        settings = get_settings()
        pmids = await pubmed_service.search(
            query=pubmed_query, max_results=settings.max_results_per_search
        )

        if not pmids:
            return {
                "success": True,
                "message": "검색 결과가 없습니다",
                "articles": [],
                "session_id": None,
            }

        # 논문 상세 정보 조회
        article_infos = await pubmed_service.fetch_articles(pmids)

        # AI 번역 (DB 저장 없이)
        articles = []
        for info in article_infos:
            # 한글 요약 생성
            translation = await ollama_service.translate_abstract(info.abstract)

            # 구조화된 요약 생성
            abstract_ko = translation.summary
            if translation.method:
                abstract_ko += f"\n\n【방법】{translation.method}"
            if translation.result:
                abstract_ko += f"\n\n【결과】{translation.result}"
            if translation.conclusion:
                abstract_ko += f"\n\n【결론】{translation.conclusion}"

            articles.append(
                {
                    "pmid": info.pmid,
                    "title": info.title,
                    "authors": info.authors,
                    "journal": info.journal,
                    "pub_date": info.pub_date,
                    "abstract_en": info.abstract,  # SPEC-OUTPUT-FORMAT-001: 영어 원문
                    "abstract_ko": abstract_ko,
                    "doi": info.doi,  # SPEC-OUTPUT-FORMAT-001: DOI 추가
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{info.pmid}/",
                }
            )

        # SPEC-OUTPUT-FORMAT-001: 세션 캐시에 저장 (HTML 다운로드용)
        session_id = str(uuid.uuid4())
        _search_result_cache[session_id] = {
            "articles": articles,
            "query": pubmed_query,
            "timestamp": datetime.utcnow().isoformat(),
        }

        return {
            "success": True,
            "message": f"검색 완료: {len(articles)}건의 논문이 검색되었습니다",
            "articles": articles,
            "session_id": session_id,  # SPEC-OUTPUT-FORMAT-001: 다운로드용 세션 ID
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"검색 실패: {str(e)}") from e


def is_valid_email(email: str) -> bool:
    """간단한 이메일 형식 검증"""
    # 기본적인 이메일 패턴 검증 (@ 포함, 도메인 존재)
    import re

    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


@router.post("/send-email-once")
async def send_email_once(
    pubmed_query: str = Form(...),
    email: str = Form(...),
):
    """일회성 이메일 발송 (구독 생성 없이)

    SPEC-EMAIL-BUTTON-001: 검색 결과를 이메일로 발송합니다.
    구독을 생성하지 않고, DB에 저장하지 않습니다.
    SPEC-OUTPUT-FORMAT-001: 결과를 세션에 캐시하여 HTML 다운로드 지원.
    """
    import uuid

    # 이메일 형식 검증
    if not is_valid_email(email):
        raise HTTPException(status_code=422, detail="유효하지 않은 이메일 형식입니다.")

    # 빈 쿼리 검증
    if not pubmed_query or not pubmed_query.strip():
        raise HTTPException(status_code=422, detail="검색 쿼리가 비어있습니다.")

    try:
        # PubMed 검색 (설정값 사용: 기본 50개)
        settings = get_settings()
        pmids = await pubmed_service.search(
            query=pubmed_query, max_results=settings.max_results_per_search
        )

        if not pmids:
            return {
                "success": True,
                "message": "검색 결과가 없습니다. 이메일이 발송되지 않았습니다.",
                "articles": [],
                "email_sent": False,
                "session_id": None,
            }

        # 논문 상세 정보 조회
        article_infos = await pubmed_service.fetch_articles(pmids)

        # AI 번역 및 EmailArticle 객체 생성 (DB 저장 없이)
        email_articles: list[EmailArticle] = []
        response_articles = []

        for info in article_infos:
            # 한글 요약 생성
            translation = await ollama_service.translate_abstract(info.abstract)

            # 구조화된 요약 생성
            abstract_ko = translation.summary
            if translation.method:
                abstract_ko += f"\n\n【방법】{translation.method}"
            if translation.result:
                abstract_ko += f"\n\n【결과】{translation.result}"
            if translation.conclusion:
                abstract_ko += f"\n\n【결론】{translation.conclusion}"

            # EmailArticle 객체 생성 (EmailService 호환)
            email_article = EmailArticle(
                pmid=info.pmid,
                title=info.title,
                authors=info.authors,
                journal=info.journal,
                pub_date=info.pub_date,
                abstract_en=info.abstract,
                abstract_ko=abstract_ko,
                doi=info.doi,
                url=f"https://pubmed.ncbi.nlm.nih.gov/{info.pmid}/",
            )
            email_articles.append(email_article)

            # 응답용 딕셔너리 (SPEC-OUTPUT-FORMAT-001: 영어 원문, DOI 추가)
            response_articles.append(
                {
                    "pmid": info.pmid,
                    "title": info.title,
                    "authors": info.authors,
                    "journal": info.journal,
                    "pub_date": info.pub_date,
                    "abstract_en": info.abstract,
                    "abstract_ko": abstract_ko,
                    "doi": info.doi,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{info.pmid}/",
                }
            )

        # 이메일 발송 (DB 저장 없이)
        email_sent = False
        email_error = None
        if email_articles:
            try:
                from pubmed_subs.services.email_service import EmailService

                email_service = EmailService()
                email_sent = await email_service.send_articles(
                    to_email=email,
                    subscription_name="일회성 검색",
                    articles=email_articles,  # type: ignore[arg-type]
                )
            except Exception as e:
                email_error = str(e)

        # SPEC-OUTPUT-FORMAT-001: 세션 캐시에 저장 (HTML 다운로드용)
        session_id = str(uuid.uuid4())
        _search_result_cache[session_id] = {
            "articles": response_articles,
            "query": pubmed_query,
            "timestamp": datetime.utcnow().isoformat(),
        }

        return {
            "success": True,
            "message": f"검색 완료: {len(response_articles)}건의 논문이 검색되었습니다"
            + (" (이메일 발송 완료)" if email_sent else " (이메일 발송 실패)"),
            "articles": response_articles,
            "email_sent": email_sent,
            "email_error": email_error,
            "session_id": session_id,  # SPEC-OUTPUT-FORMAT-001: 다운로드용 세션 ID
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"이메일 발송 실패: {str(e)}") from e


@router.post("/subscribe")
async def subscribe(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    natural_query: str = Form(...),
    pubmed_query: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """새 구독 추가

    Accept 헤더가 application/json인 경우 JSON 응답 반환,
    그렇지 않으면 리다이렉트 응답 반환
    """
    try:
        subscription = Subscription(
            name=name,
            email=email,
            natural_query=natural_query,
            pubmed_query=pubmed_query,
            is_active=True,
        )
        db.add(subscription)
        await db.commit()
        await db.refresh(subscription)

        if wants_json_response(request):
            return {
                "success": True,
                "subscription_id": subscription.id,
                "message": "구독이 생성되었습니다",
            }
        return RedirectResponse(url="/", status_code=303)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"구독 추가 실패: {str(e)}") from e


@router.post("/run-now/{subscription_id}")
async def run_now(
    subscription_id: int,
    db: AsyncSession = Depends(get_db),
):
    """구독 즉시 실행"""
    try:
        # 구독 조회
        result = await db.execute(select(Subscription).where(Subscription.id == subscription_id))
        subscription = result.scalar_one_or_none()

        if not subscription:
            raise HTTPException(status_code=404, detail="구독을 찾을 수 없습니다")

        # 이미 검색한 PMID 조회
        history_result = await db.execute(
            select(SearchHistory.pmid).where(SearchHistory.subscription_id == subscription_id)
        )
        existing_pmids = [row[0] for row in history_result.fetchall()]

        # PubMed 검색
        new_pmids = await pubmed_service.search(
            query=subscription.pubmed_query,
            exclude_pmids=existing_pmids,
        )

        if not new_pmids:
            return {
                "success": True,
                "message": "새 논문이 없습니다",
                "articles": [],
            }

        # 논문 상세 정보 조회
        article_infos = await pubmed_service.fetch_articles(new_pmids)

        # 논문 저장 및 번역
        new_articles = []
        for info in article_infos:
            # 한글 요약 생성
            translation = await ollama_service.translate_abstract(info.abstract)

            # 구조화된 요약 생성
            abstract_ko = translation.summary
            if translation.method:
                abstract_ko += f"\n\n【방법】{translation.method}"
            if translation.result:
                abstract_ko += f"\n\n【결과】{translation.result}"
            if translation.conclusion:
                abstract_ko += f"\n\n【결론】{translation.conclusion}"

            # 논문 저장
            article = Article(
                subscription_id=subscription.id,
                pmid=info.pmid,
                title=info.title,
                authors=info.authors,
                journal=info.journal,
                pub_date=info.pub_date,
                abstract_en=info.abstract,
                abstract_ko=abstract_ko,
                doi=info.doi,
                url=f"https://pubmed.ncbi.nlm.nih.gov/{info.pmid}/",
            )
            db.add(article)
            new_articles.append(article)

            # 검색 이력 저장
            history = SearchHistory(
                subscription_id=subscription.id,
                pmid=info.pmid,
            )
            db.add(history)

        # 구독 마지막 실행 시간 업데이트
        subscription.last_run_at = datetime.utcnow()
        await db.commit()

        # 이메일 발송 (실패해도 논문 저장은 유지)
        email_sent = False
        email_error = None
        if new_articles and subscription.email:
            try:
                from pubmed_subs.services.email_service import EmailService

                email_service = EmailService()
                email_sent = await email_service.send_articles(
                    to_email=subscription.email,
                    subscription_name=subscription.name,
                    articles=new_articles,
                )
            except Exception as e:
                email_error = str(e)

        return {
            "success": True,
            "message": f"새 논문 {len(new_articles)}건 검색됨",
            "email_sent": email_sent,
            "email_error": email_error,
            "articles": [
                {
                    "pmid": a.pmid,
                    "title": a.title,
                    "authors": a.authors,
                    "journal": a.journal,
                    "abstract_ko": a.abstract_ko,
                    "url": a.url,
                }
                for a in new_articles
            ],
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"실행 실패: {str(e)}") from e


@router.post("/cancel/{subscription_id}")
async def cancel_subscription(
    request: Request,
    subscription_id: int,
    db: AsyncSession = Depends(get_db),
):
    """구독 취소 (비활성화)

    Accept 헤더가 application/json인 경우 JSON 응답 반환,
    그렇지 않으면 리다이렉트 응답 반환
    """
    try:
        result = await db.execute(select(Subscription).where(Subscription.id == subscription_id))
        subscription = result.scalar_one_or_none()

        if not subscription:
            raise HTTPException(status_code=404, detail="구독을 찾을 수 없습니다")

        subscription.is_active = False
        await db.commit()

        if wants_json_response(request):
            return {"success": True, "message": "구독이 비활성화되었습니다."}
        return RedirectResponse(url="/", status_code=303)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"구독 취소 실패: {str(e)}") from e


@router.post("/delete/{subscription_id}")
async def delete_subscription(
    request: Request,
    subscription_id: int,
    db: AsyncSession = Depends(get_db),
):
    """구독 완전 삭제

    Accept 헤더가 application/json인 경우 JSON 응답 반환,
    그렇지 않으면 리다이렉트 응답 반환
    """
    try:
        result = await db.execute(select(Subscription).where(Subscription.id == subscription_id))
        subscription = result.scalar_one_or_none()

        if not subscription:
            raise HTTPException(status_code=404, detail="구독을 찾을 수 없습니다")

        # 관련 데이터 삭제 (cascade로 자동 삭제되지만 명시적으로)
        await db.execute(
            delete(SearchHistory).where(SearchHistory.subscription_id == subscription_id)
        )
        await db.execute(delete(Article).where(Article.subscription_id == subscription_id))
        await db.delete(subscription)
        await db.commit()

        if wants_json_response(request):
            return {"success": True, "message": "구독이 삭제되었습니다."}
        return RedirectResponse(url="/", status_code=303)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"구독 삭제 실패: {str(e)}") from e


@router.post("/activate/{subscription_id}")
async def activate_subscription(
    request: Request,
    subscription_id: int,
    db: AsyncSession = Depends(get_db),
):
    """구독 재활성화

    Accept 헤더가 application/json인 경우 JSON 응답 반환,
    그렇지 않으면 리다이렉트 응답 반환
    """
    try:
        result = await db.execute(select(Subscription).where(Subscription.id == subscription_id))
        subscription = result.scalar_one_or_none()

        if not subscription:
            raise HTTPException(status_code=404, detail="구독을 찾을 수 없습니다")

        subscription.is_active = True
        await db.commit()

        if wants_json_response(request):
            return {"success": True, "message": "구독이 활성화되었습니다."}
        return RedirectResponse(url="/", status_code=303)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"구독 활성화 실패: {str(e)}") from e


@router.get("/articles/{subscription_id}", response_class=HTMLResponse)
async def view_articles(
    request: Request,
    subscription_id: int,
    db: AsyncSession = Depends(get_db),
):
    """구독의 논문 목록 조회"""
    # 구독 조회
    result = await db.execute(select(Subscription).where(Subscription.id == subscription_id))
    subscription = result.scalar_one_or_none()

    if not subscription:
        raise HTTPException(status_code=404, detail="구독을 찾을 수 없습니다")

    # 논문 목록 조회
    articles_result = await db.execute(
        select(Article)
        .where(Article.subscription_id == subscription_id)
        .order_by(Article.created_at.desc())
    )
    articles = articles_result.scalars().all()

    return templates.TemplateResponse(
        "articles.html",
        {
            "request": request,
            "subscription": subscription,
            "articles": articles,
        },
    )


@router.get("/health")
async def health_check():
    """서비스 상태 확인"""
    ollama_ok = await ollama_service.check_health()

    return {
        "status": "healthy",
        "services": {
            "ollama": "ok" if ollama_ok else "unavailable",
        },
    }


def _escape_html_allow_formatting(text: str) -> str:
    """HTML 이스케이프하되 안전한 포맷팅 태그는 유지

    <sub>, <sup>, <i>, <b>, <em>, <strong> 태그만 허용합니다.
    과학 논문 초록에서 화학식(H₂O), 수식 등에 필요합니다.
    """
    import html
    import re

    # 허용할 태그 목록 (여는/닫는 태그 모두)
    allowed_tags = ["sub", "sup", "i", "b", "em", "strong"]

    # 1. 허용 태그를 임시 플레이스홀더로 대체
    placeholders: list[tuple[str, str]] = []
    for tag in allowed_tags:
        # 여는 태그와 닫는 태그 패턴
        for pattern in [rf"<{tag}>", rf"</{tag}>", rf"<{tag.upper()}>", rf"</{tag.upper()}>"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                placeholder = f"__TAG_PLACEHOLDER_{len(placeholders)}__"
                placeholders.append((placeholder, match.lower()))
                text = text.replace(match, placeholder, 1)

    # 2. 나머지 HTML 이스케이프
    text = html.escape(text)

    # 3. 플레이스홀더를 원래 태그로 복원
    for placeholder, original in placeholders:
        text = text.replace(placeholder, original)

    return text


def _markdown_bold_to_html(text: str) -> str:
    """마크다운 볼드(**text**)를 HTML <strong>으로 변환"""
    import re

    # **text** 패턴을 <strong>text</strong>로 변환
    # 단, 줄바꿈이나 : 뒤의 내용이 아닌 레이블만 변환
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)


def _build_download_html(articles: list[dict], query: str) -> str:
    """다운로드용 HTML 생성 (SPEC-OUTPUT-FORMAT-001)"""
    import html
    from datetime import datetime as dt

    # 섹션별 색상
    section_colors = {
        "【방법】": ("#10b981", "방법"),
        "【결과】": ("#3b82f6", "결과"),
        "【결론】": ("#8b5cf6", "결론"),
    }

    articles_html = ""
    for i, article in enumerate(articles, 1):
        # 한글 초록 섹션 파싱
        korean_html = ""
        if article.get("abstract_ko"):
            parts = article["abstract_ko"].split("\n\n")
            for part in parts:
                part = part.strip()
                if not part:
                    continue
                matched = False
                for marker, (color, title) in section_colors.items():
                    if marker in part:
                        # 마크다운 **볼드**를 HTML로 변환
                        content = _markdown_bold_to_html(
                            html.escape(part.replace(marker, "").strip())
                        )
                        korean_html += f"""
<div style="margin: 10px 0; padding: 10px; background-color: #f5f5f5;
border-left: 3px solid {color}; border-radius: 4px;">
<p style="margin: 0 0 5px 0; font-weight: bold;
color: {color}; font-size: 14px;">{title}</p>
<p style="margin: 0; line-height: 1.6; color: #444; font-size: 14px;">
{content}</p>
</div>"""
                        matched = True
                        break
                if not matched:
                    # 마크다운 **볼드**를 HTML로 변환
                    korean_html += f"""
<p style="margin: 0 0 10px 0; line-height: 1.6;
color: #333; font-size: 14px;">{_markdown_bold_to_html(html.escape(part))}</p>"""

        # 영어 초록 (있는 경우) - <sub>, <sup> 등 안전한 태그 허용
        english_html = ""
        if article.get("abstract_en"):
            english_html = f"""
<div style="margin-top: 15px; padding: 15px; background-color: #F0F8FF;
border-left: 4px solid #2A7AE2; border-radius: 4px;">
<p style="margin: 0 0 8px 0; font-weight: bold; color: #1a73e8;">
English Abstract:</p>
<p style="margin: 0; line-height: 1.6; color: #333; font-size: 14px;">
{_escape_html_allow_formatting(article["abstract_en"])}</p>
</div>"""

        # DOI 링크
        doi_html = ""
        if article.get("doi"):
            doi_link = f"https://doi.org/{article['doi']}"
            doi_html = f""" | <a href="{doi_link}"
style="color: #1a73e8; text-decoration: none;">DOI: {article["doi"]}</a>"""

        articles_html += f"""
<div style="margin-bottom: 30px; padding: 20px; border: 1px solid #e0e0e0;
border-radius: 8px; background-color: #ffffff;">
<h3 style="margin: 0 0 10px 0; color: #1a73e8; font-size: 18px;">
{i}. {html.escape(article.get("title", ""))}</h3>
<p style="margin: 5px 0; color: #666; font-size: 14px;">
<strong>저자:</strong> {html.escape(article.get("authors", ""))}</p>
<p style="margin: 5px 0; color: #444; font-size: 14px; font-style: italic;">
<strong style="font-style: normal;">저널:</strong>
<strong><em>{html.escape(article.get("journal", ""))}</em></strong>
| {html.escape(article.get("pub_date", ""))}</p>
{english_html}
<div style="margin-top: 15px;">
<p style="margin: 0 0 8px 0; font-weight: bold; color: #333;">한글 초록 요약:</p>
{korean_html}
</div>
<p style="margin-top: 15px;">
<a href="{article.get("url", "")}" style="color: #1a73e8; text-decoration: none;">
PubMed에서 보기 →</a>{doi_html}</p>
</div>"""

    # 스타일 변수
    body_style = (
        "font-family: 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif; "
        "line-height: 1.6; color: #333; max-width: 800px; "
        "margin: 0 auto; padding: 20px;"
    )
    header_style = (
        "background-color: #1a73e8; color: white; padding: 20px; border-radius: 8px 8px 0 0;"
    )
    content_style = "background-color: #f5f5f5; padding: 20px; border-radius: 0 0 8px 8px;"

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PubMed 검색 결과 - {html.escape(query)}</title>
</head>
<body style="{body_style}">
<div style="{header_style}">
<h1 style="margin: 0; font-size: 24px;">📚 PubMed 검색 결과</h1>
<p style="margin: 10px 0 0 0; opacity: 0.9;">쿼리: {html.escape(query)}</p>
<p style="margin: 5px 0 0 0; opacity: 0.7; font-size: 12px;">
생성일: {dt.now().strftime("%Y-%m-%d %H:%M")}</p>
</div>
<div style="{content_style}">
<p style="margin: 0 0 20px 0; color: #666;">
검색 결과 <strong>{len(articles)}건</strong></p>
{articles_html}
<hr style="border: none; border-top: 1px solid #e0e0e0; margin: 30px 0;">
<p style="color: #999; font-size: 12px; text-align: center;">
이 문서는 PubMed 자동 검색 시스템에서 생성되었습니다.</p>
</div>
</body>
</html>"""


@router.post("/send-cached-email/{session_id}")
async def send_cached_email(session_id: str, email: str = Form(...)):
    """캐시된 검색 결과를 이메일로 발송 (SPEC-OUTPUT-FORMAT-001: Milestone 3)

    이미 검색+번역된 결과를 재사용하여 이메일만 발송합니다.
    중복 API 호출과 AI 번역을 방지합니다.
    """
    import uuid as uuid_module

    # 이메일 형식 검증
    if not is_valid_email(email):
        raise HTTPException(status_code=422, detail="유효하지 않은 이메일 형식입니다.")

    # 세션 ID 검증
    try:
        uuid_module.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="유효하지 않은 세션 ID입니다.") from None

    # 캐시에서 결과 조회
    cached = _search_result_cache.get(session_id)
    if not cached:
        raise HTTPException(
            status_code=404, detail="검색 결과를 찾을 수 없습니다. 다시 검색해주세요."
        )

    articles = cached["articles"]
    if not articles:
        return {
            "success": True,
            "message": "검색 결과가 없습니다. 이메일이 발송되지 않았습니다.",
            "email_sent": False,
        }

    # 캐시된 결과를 EmailArticle 객체로 변환
    email_articles: list[EmailArticle] = []
    for article in articles:
        email_article = EmailArticle(
            pmid=article["pmid"],
            title=article["title"],
            authors=article["authors"],
            journal=article["journal"],
            pub_date=article["pub_date"],
            abstract_en=article.get("abstract_en"),
            abstract_ko=article.get("abstract_ko"),
            doi=article.get("doi"),
            url=article["url"],
        )
        email_articles.append(email_article)

    # 이메일 발송
    email_sent = False
    email_error = None
    try:
        from pubmed_subs.services.email_service import EmailService

        email_service = EmailService()
        email_sent = await email_service.send_articles(
            to_email=email,
            subscription_name="일회성 검색",
            articles=email_articles,  # type: ignore[arg-type]
        )
    except Exception as e:
        email_error = str(e)

    return {
        "success": True,
        "message": f"{len(articles)}건의 검색 결과가 이메일로 발송되었습니다."
        if email_sent
        else "이메일 발송에 실패했습니다.",
        "email_sent": email_sent,
        "email_error": email_error,
        "article_count": len(articles),
    }


@router.get("/download-results/{session_id}")
async def download_results(session_id: str):
    """검색 결과 HTML 다운로드 (SPEC-OUTPUT-FORMAT-001)

    캐시된 검색 결과를 HTML 파일로 다운로드합니다.
    """
    import uuid as uuid_module
    from datetime import datetime as dt

    # 세션 ID 검증
    try:
        uuid_module.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="유효하지 않은 세션 ID입니다.") from None

    # 캐시에서 결과 조회
    cached = _search_result_cache.get(session_id)
    if not cached:
        raise HTTPException(
            status_code=404, detail="검색 결과를 찾을 수 없습니다. 다시 검색해주세요."
        )

    # HTML 생성
    html_content = _build_download_html(cached["articles"], cached["query"])

    # 파일명 생성
    timestamp = dt.now().strftime("%Y%m%d_%H%M%S")
    filename = f"PubMed_Results_{timestamp}.html"

    # Response로 다운로드 제공
    from fastapi.responses import Response

    return Response(
        content=html_content,
        media_type="text/html; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
        },
    )
