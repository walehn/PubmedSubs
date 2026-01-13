"""
SPEC-BUTTON-AJAX-001: AJAX 버튼 유틸리티 함수 단위 테스트

JavaScript 코드의 정적 분석 및 패턴 검증
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest


class TestAjaxUtilityFunctionsStatic:
    """Milestone 1: 공통 유틸리티 함수 정적 분석 테스트"""

    @pytest.fixture
    def base_html_content(self) -> str:
        """base.html 파일 내용 로드"""
        base_path = Path(__file__).parent.parent / "src" / "pubmed_subs" / "templates" / "base.html"
        return base_path.read_text(encoding="utf-8")

    @pytest.fixture
    def index_html_content(self) -> str:
        """index.html 파일 내용 로드"""
        index_path = (
            Path(__file__).parent.parent / "src" / "pubmed_subs" / "templates" / "index.html"
        )
        return index_path.read_text(encoding="utf-8")

    def test_ajax_error_class_defined(self, base_html_content: str):
        """AjaxError 클래스가 정의되어 있는지 확인"""
        assert "class AjaxError extends Error" in base_html_content

    def test_ajax_error_has_status_code_property(self, base_html_content: str):
        """AjaxError 클래스가 statusCode 속성을 가지는지 확인"""
        assert "this.statusCode = statusCode" in base_html_content

    def test_ajax_error_has_response_property(self, base_html_content: str):
        """AjaxError 클래스가 response 속성을 가지는지 확인"""
        assert "this.response = response" in base_html_content

    def test_get_status_message_function_defined(self, base_html_content: str):
        """getStatusMessage 함수가 정의되어 있는지 확인"""
        assert "function getStatusMessage(statusCode)" in base_html_content

    def test_get_status_message_has_korean_messages(self, base_html_content: str):
        """getStatusMessage가 한국어 메시지를 포함하는지 확인"""
        korean_patterns = [
            "잘못된 요청",
            "인증이 필요",
            "서버",
            "찾을 수 없",
        ]
        for pattern in korean_patterns:
            assert pattern in base_html_content, f"한국어 메시지 '{pattern}'이 없습니다."

    def test_ajax_request_function_defined(self, base_html_content: str):
        """ajaxRequest 함수가 정의되어 있는지 확인"""
        assert "async function ajaxRequest(url, options = {})" in base_html_content

    def test_ajax_request_supports_timeout(self, base_html_content: str):
        """ajaxRequest가 타임아웃을 지원하는지 확인"""
        assert "timeout = 30000" in base_html_content
        assert "AbortController" in base_html_content

    def test_ajax_request_supports_on_progress(self, base_html_content: str):
        """ajaxRequest가 onProgress 콜백을 지원하는지 확인"""
        assert "onProgress = null" in base_html_content
        assert "onProgress(elapsed)" in base_html_content

    def test_show_retryable_toast_function_defined(self, base_html_content: str):
        """showRetryableToast 함수가 정의되어 있는지 확인"""
        assert "function showRetryableToast(message, onRetry" in base_html_content

    def test_show_retryable_toast_has_retry_button(self, base_html_content: str):
        """showRetryableToast가 재시도 버튼을 생성하는지 확인"""
        assert "retry-btn" in base_html_content
        assert "재시도" in base_html_content

    def test_set_loading_with_progress_function_defined(self, base_html_content: str):
        """setLoadingWithProgress 함수가 정의되어 있는지 확인"""
        assert "function setLoadingWithProgress(element, isLoading" in base_html_content

    def test_set_loading_with_progress_sets_aria_busy(self, base_html_content: str):
        """setLoadingWithProgress가 aria-busy 속성을 설정하는지 확인"""
        assert "setAttribute('aria-busy', 'true')" in base_html_content
        assert "setAttribute('aria-busy', 'false')" in base_html_content


class TestButtonEventHandlersStatic:
    """버튼 이벤트 핸들러 정적 분석 테스트"""

    @pytest.fixture
    def index_html_content(self) -> str:
        """index.html 파일 내용 로드"""
        index_path = (
            Path(__file__).parent.parent / "src" / "pubmed_subs" / "templates" / "index.html"
        )
        return index_path.read_text(encoding="utf-8")

    def test_run_now_btn_uses_ajax_request(self, index_html_content: str):
        """run-now-btn이 ajaxRequest를 사용하는지 확인"""
        # run-now-btn 섹션 찾기
        assert "Run Now Button (in form) - SPEC-BUTTON-AJAX-001 Milestone 2" in index_html_content
        # ajaxRequest 사용 확인
        run_now_section = index_html_content.split("Run Now Button (in form)")[1].split(
            "Subscribe Form Submit"
        )[0]
        assert "ajaxRequest('/subscribe'" in run_now_section

    def test_run_now_btn_has_timeout(self, index_html_content: str):
        """run-now-btn이 타임아웃을 설정하는지 확인"""
        run_now_section = index_html_content.split("Run Now Button (in form)")[1].split(
            "Subscribe Form Submit"
        )[0]
        assert "timeout: 60000" in run_now_section

    def test_run_now_btn_disables_related_buttons(self, index_html_content: str):
        """run-now-btn이 관련 버튼을 비활성화하는지 확인"""
        run_now_section = index_html_content.split("Run Now Button (in form)")[1].split(
            "Subscribe Form Submit"
        )[0]
        assert "submitBtn.disabled = true" in run_now_section

    def test_run_now_btn_shows_retry_on_timeout(self, index_html_content: str):
        """run-now-btn이 타임아웃 시 재시도 옵션을 제공하는지 확인"""
        run_now_section = index_html_content.split("Run Now Button (in form)")[1].split(
            "Subscribe Form Submit"
        )[0]
        assert "showRetryableToast" in run_now_section

    def test_generate_btn_has_progress_messages(self, index_html_content: str):
        """generate-btn이 진행 상태 메시지를 가지는지 확인"""
        gen_section = index_html_content.split("Generate Query - SPEC-BUTTON-AJAX-001")[1].split(
            "Run Now Button"
        )[0]
        assert "progressMessages" in gen_section
        assert "AI 분석 중" in gen_section
        assert "쿼리를 생성하고 있습니다" in gen_section

    def test_generate_btn_has_60s_timeout(self, index_html_content: str):
        """generate-btn이 60초 타임아웃을 가지는지 확인"""
        gen_section = index_html_content.split("Generate Query - SPEC-BUTTON-AJAX-001")[1].split(
            "Run Now Button"
        )[0]
        assert "timeout: 60000" in gen_section

    def test_form_submit_has_30s_timeout(self, index_html_content: str):
        """구독 폼 제출이 30초 타임아웃을 가지는지 확인"""
        form_section = index_html_content.split("Subscribe Form Submit - SPEC-BUTTON-AJAX-001")[
            1
        ].split("Run Subscription")[0]
        assert "timeout: 30000" in form_section

    def test_run_subscription_has_120s_timeout(self, index_html_content: str):
        """run-subscription이 120초 타임아웃을 가지는지 확인"""
        run_sub_section = index_html_content.split(
            "Run Subscription Buttons - SPEC-BUTTON-AJAX-001"
        )[1].split("Show Modal")[0]
        assert "timeout: 120000" in run_sub_section

    def test_run_subscription_has_ai_translation_messages(self, index_html_content: str):
        """run-subscription이 AI 번역 관련 진행 메시지를 가지는지 확인"""
        run_sub_section = index_html_content.split(
            "Run Subscription Buttons - SPEC-BUTTON-AJAX-001"
        )[1].split("Show Modal")[0]
        assert "AI가 논문을 분석" in run_sub_section
        assert "초록을 번역" in run_sub_section

    def test_all_buttons_have_double_click_prevention(self, index_html_content: str):
        """모든 버튼이 중복 클릭 방지를 가지는지 확인"""
        # 각 버튼 섹션에서 중복 클릭 방지 확인
        sections = [
            "Generate Query - SPEC-BUTTON-AJAX-001",
            "Run Now Button (in form) - SPEC-BUTTON-AJAX-001",
            "Subscribe Form Submit - SPEC-BUTTON-AJAX-001",
            "Run Subscription Buttons - SPEC-BUTTON-AJAX-001",
        ]
        for section_marker in sections:
            assert section_marker in index_html_content, f"섹션 마커 '{section_marker}'가 없습니다."

        # disabled 체크 패턴 확인
        assert index_html_content.count("if (") > 0
        assert "disabled) return" in index_html_content


class TestAccessibilityRequirements:
    """NFR-003: 접근성 요구사항 테스트"""

    @pytest.fixture
    def base_html_content(self) -> str:
        """base.html 파일 내용 로드"""
        base_path = Path(__file__).parent.parent / "src" / "pubmed_subs" / "templates" / "base.html"
        return base_path.read_text(encoding="utf-8")

    def test_aria_busy_attribute_is_set(self, base_html_content: str):
        """aria-busy 속성이 설정되는지 확인"""
        assert "aria-busy" in base_html_content
        assert "setAttribute('aria-busy', 'true')" in base_html_content

    def test_aria_busy_is_removed_after_loading(self, base_html_content: str):
        """로딩 후 aria-busy가 false로 설정되는지 확인"""
        assert "setAttribute('aria-busy', 'false')" in base_html_content

    def test_close_button_has_aria_label(self, base_html_content: str):
        """닫기 버튼에 aria-label이 있는지 확인"""
        assert 'aria-label="닫기"' in base_html_content


class TestCodeQuality:
    """코드 품질 테스트"""

    @pytest.fixture
    def base_html_content(self) -> str:
        """base.html 파일 내용 로드"""
        base_path = Path(__file__).parent.parent / "src" / "pubmed_subs" / "templates" / "base.html"
        return base_path.read_text(encoding="utf-8")

    @pytest.fixture
    def index_html_content(self) -> str:
        """index.html 파일 내용 로드"""
        index_path = (
            Path(__file__).parent.parent / "src" / "pubmed_subs" / "templates" / "index.html"
        )
        return index_path.read_text(encoding="utf-8")

    def test_no_console_log_in_production_code(self, base_html_content: str):
        """base.html에 console.log가 없는지 확인 (디버깅 코드 제거)"""
        # console.error와 console.warn은 허용
        console_logs = re.findall(r"console\.log\(", base_html_content)
        assert len(console_logs) == 0, f"console.log가 {len(console_logs)}개 발견됨"

    def test_functions_have_jsdoc_comments(self, base_html_content: str):
        """주요 함수들이 JSDoc 주석을 가지는지 확인"""
        jsdoc_patterns = [
            "@param",
            "@returns",
        ]
        for pattern in jsdoc_patterns:
            assert pattern in base_html_content, f"JSDoc 패턴 '{pattern}'이 없습니다."

    def test_error_handling_uses_try_catch(self, index_html_content: str):
        """오류 처리가 try-catch를 사용하는지 확인"""
        try_catch_count = index_html_content.count("try {")
        assert try_catch_count >= 4, f"try-catch가 {try_catch_count}개만 발견됨 (최소 4개 필요)"

    def test_finally_blocks_clean_up_state(self, index_html_content: str):
        """finally 블록이 상태를 정리하는지 확인"""
        finally_count = index_html_content.count("} finally {")
        assert finally_count >= 4, f"finally 블록이 {finally_count}개만 발견됨 (최소 4개 필요)"
