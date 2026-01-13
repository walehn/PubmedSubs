"""API 라우터 정의

웹 UI와 API 엔드포인트를 정의합니다.
"""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from pubmed_subs.models.database import get_db
from pubmed_subs.models.subscription import Article, SearchHistory, Subscription
from pubmed_subs.services.ollama_service import OllamaService
from pubmed_subs.services.pubmed_service import PubMedService
from pubmed_subs.services.scheduler_service import SchedulerService

router = APIRouter()
templates = Jinja2Templates(directory="src/pubmed_subs/templates")


def wants_json_response(request: Request) -> bool:
    """Accept 헤더를 확인하여 JSON 응답 여부를 결정합니다."""
    accept_header = request.headers.get("accept", "")
    return "application/json" in accept_header


# 서비스 인스턴스
ollama_service = OllamaService()
pubmed_service = PubMedService()
scheduler_service = SchedulerService()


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


@router.post("/subscribe")
async def subscribe(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    natural_query: str = Form(...),
    pubmed_query: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """새 구독 추가"""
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

        return RedirectResponse(url="/", status_code=303)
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

        return {
            "success": True,
            "message": f"새 논문 {len(new_articles)}건 검색됨",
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
