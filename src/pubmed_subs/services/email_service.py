"""Gmail API 서비스

Google Gmail API를 사용하여 검색 결과를 이메일로 발송합니다.
"""

from __future__ import annotations

import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from pubmed_subs.config import get_settings
from pubmed_subs.models.subscription import Article

# Gmail API 스코프 (메일 전송 권한)
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


class EmailService:
    """Gmail API 이메일 서비스 클래스"""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.credentials: Credentials | None = None
        self.service = None

    def _get_credentials(self) -> Credentials:
        """OAuth 인증 정보 로드 또는 생성"""
        creds = None
        token_path = Path(self.settings.gmail_token_path)
        client_id_path = Path(self.settings.gmail_client_id_path)

        # 기존 토큰 로드
        if token_path.exists():
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

        # 토큰이 없거나 유효하지 않으면 갱신 또는 재인증
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not client_id_path.exists():
                    raise FileNotFoundError(
                        f"client_id.json 파일을 찾을 수 없습니다: {client_id_path}"
                    )
                flow = InstalledAppFlow.from_client_secrets_file(str(client_id_path), SCOPES)
                creds = flow.run_local_server(port=0)

            # 토큰 저장
            with open(token_path, "w") as token:
                token.write(creds.to_json())

        return creds

    def _get_service(self):
        """Gmail API 서비스 객체 반환"""
        if self.service is None:
            self.credentials = self._get_credentials()
            self.service = build("gmail", "v1", credentials=self.credentials)
        return self.service

    async def send_articles(
        self,
        to_email: str,
        subscription_name: str,
        articles: list[Article],
    ) -> bool:
        """논문 검색 결과를 이메일로 발송

        Args:
            to_email: 수신자 이메일 주소
            subscription_name: 구독 이름
            articles: 발송할 논문 목록

        Returns:
            bool: 발송 성공 여부
        """
        if not articles:
            return False

        subject = f"[PubMed 알림] {subscription_name} - 새 논문 {len(articles)}건"
        html_content = self._build_html_email(subscription_name, articles)

        return await self._send_email(to_email, subject, html_content)

    def _build_section_html(self, title: str, content: str, color: str) -> str:
        """섹션별 HTML 생성 (방법/결과/결론)"""
        return f"""
<div style="margin: 10px 0; padding: 10px; background-color: #f5f5f5;
border-left: 3px solid {color}; border-radius: 4px;">
<p style="margin: 0 0 5px 0; font-weight: bold;
color: {color}; font-size: 14px;">{title}</p>
<p style="margin: 0; line-height: 1.6; color: #444; font-size: 14px;">
{content}</p>
</div>"""

    def _build_english_abstract_html(self, abstract: str) -> str:
        """영어 원문 초록 HTML 생성"""
        return f"""
<div style="margin-top: 15px; padding: 15px; background-color: #F0F8FF;
border-left: 4px solid #2A7AE2; border-radius: 4px;">
<p style="margin: 0 0 8px 0; font-weight: bold;
color: #1a73e8;">English Abstract:</p>
<p style="margin: 0; line-height: 1.6; color: #333; font-size: 14px;">
{abstract}</p>
</div>"""

    def _build_korean_summary_html(self, abstract_ko: str) -> str:
        """한글 요약 HTML 생성 (섹션별 분리)"""
        html = """<div style="margin-top: 15px;">
<p style="margin: 0 0 8px 0; font-weight: bold; color: #333;">
한글 초록 요약:</p>"""

        section_colors = {
            "【방법】": ("#10b981", "방법"),
            "【결과】": ("#3b82f6", "결과"),
            "【결론】": ("#8b5cf6", "결론"),
        }

        parts = abstract_ko.split("\n\n")
        for part in parts:
            part = part.strip()
            if not part:
                continue

            matched = False
            for marker, (color, title) in section_colors.items():
                if marker in part:
                    content = part.replace(marker, "").strip()
                    html += self._build_section_html(title, content, color)
                    matched = True
                    break

            if not matched:
                html += f"""
<p style="margin: 0 0 10px 0; line-height: 1.6;
color: #333; font-size: 14px;">{part}</p>"""

        html += "</div>"
        return html

    def _build_html_email(self, subscription_name: str, articles: list[Article]) -> str:
        """HTML 형식의 이메일 본문 생성 (SPEC-OUTPUT-FORMAT-001)"""
        articles_html = ""
        for i, article in enumerate(articles, 1):
            # 영어 원문 초록 섹션
            english_html = ""
            if article.abstract_en:
                english_html = self._build_english_abstract_html(article.abstract_en)

            # 한글 요약 섹션별 분리
            korean_html = ""
            if article.abstract_ko:
                korean_html = self._build_korean_summary_html(article.abstract_ko)

            # DOI 링크
            doi_html = ""
            if article.doi:
                doi_link = f"https://doi.org/{article.doi}"
                doi_html = f""" | <a href="{doi_link}"
style="color: #1a73e8; text-decoration: none;">DOI: {article.doi}</a>"""

            articles_html += f"""
<div style="margin-bottom: 30px; padding: 20px; border: 1px solid #e0e0e0;
border-radius: 8px; background-color: #ffffff;">
<h3 style="margin: 0 0 10px 0; color: #1a73e8; font-size: 18px;">
{i}. {article.title}</h3>
<p style="margin: 5px 0; color: #666; font-size: 14px;">
<strong>저자:</strong> {article.authors}</p>
<p style="margin: 5px 0; color: #444; font-size: 14px; font-style: italic;">
<strong style="font-style: normal;">저널:</strong>
<strong><em>{article.journal}</em></strong> | {article.pub_date}</p>
{english_html}
{korean_html}
<p style="margin-top: 15px;">
<a href="{article.pubmed_url}" style="color: #1a73e8; text-decoration: none;">
PubMed에서 보기 →</a>{doi_html}</p>
</div>"""

        # 스타일 변수 분리 (린터 라인 길이 준수)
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
</head>
<body style="{body_style}">
<div style="{header_style}">
<h1 style="margin: 0; font-size: 24px;">📚 PubMed 새 논문 알림</h1>
<p style="margin: 10px 0 0 0; opacity: 0.9;">구독: {subscription_name}</p>
</div>
<div style="{content_style}">
<p style="margin: 0 0 20px 0; color: #666;">
새로운 논문 <strong>{len(articles)}건</strong>이 검색되었습니다.</p>
{articles_html}
<hr style="border: none; border-top: 1px solid #e0e0e0; margin: 30px 0;">
<p style="color: #999; font-size: 12px; text-align: center;">
이 이메일은 PubMed 자동 검색 시스템에서 발송되었습니다.</p>
</div>
</body>
</html>"""

    async def _send_email(self, to: str, subject: str, html_content: str) -> bool:
        """Gmail API로 이메일 발송"""
        try:
            service = self._get_service()

            message = MIMEMultipart("alternative")
            message["to"] = to
            message["subject"] = subject

            # HTML 콘텐츠 추가
            html_part = MIMEText(html_content, "html", "utf-8")
            message.attach(html_part)

            # Base64 인코딩
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")

            # 이메일 발송
            service.users().messages().send(userId="me", body={"raw": raw}).execute()

            return True

        except Exception as e:
            print(f"이메일 발송 실패: {e}")
            return False

    def check_auth(self) -> bool:
        """Gmail API 인증 상태 확인"""
        try:
            self._get_service()
            return True
        except Exception:
            return False
