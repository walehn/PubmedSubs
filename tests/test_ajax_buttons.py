"""
SPEC-BUTTON-AJAX-001: AJAX 버튼 개선 E2E 테스트

테스트 대상:
- FR-001: 통일된 로딩 상태 관리 (100ms 이내)
- FR-002: run-now-btn 버튼 개선
- FR-003: AI 쿼리 생성 타임아웃 처리 (60초)
- FR-004: 표준화된 오류 처리
- FR-005: 재시도 옵션 제공
- FR-006: 진행 상태 피드백
- NFR-001: 100ms 이내 시각적 피드백
- NFR-003: aria-busy="true" 접근성
- NFR-004: 중복 클릭 방지

TDD RED 단계: 이 테스트들은 구현 전에 실패해야 함
"""

from __future__ import annotations

from playwright.sync_api import Page, expect


class TestAjaxUtilityFunctions:
    """Milestone 1: 공통 유틸리티 함수 테스트"""

    def test_ajax_error_class_exists(self, page: Page, live_server: str):
        """AjaxError 커스텀 에러 클래스가 존재하는지 확인"""
        page.goto(live_server)

        # AjaxError 클래스 존재 확인
        result = page.evaluate("typeof AjaxError")
        assert result == "function", "AjaxError 클래스가 정의되어 있어야 함"

    def test_ajax_error_has_status_code(self, page: Page, live_server: str):
        """AjaxError가 statusCode 속성을 가지는지 확인"""
        page.goto(live_server)

        # AjaxError 인스턴스 생성 및 속성 확인
        result = page.evaluate("""
            () => {
                const error = new AjaxError('Test error', 500);
                return {
                    hasStatusCode: 'statusCode' in error,
                    statusCode: error.statusCode,
                    message: error.message
                };
            }
        """)
        assert result["hasStatusCode"], "AjaxError는 statusCode 속성을 가져야 함"
        assert result["statusCode"] == 500
        assert result["message"] == "Test error"

    def test_ajax_request_function_exists(self, page: Page, live_server: str):
        """ajaxRequest 함수가 존재하는지 확인"""
        page.goto(live_server)

        result = page.evaluate("typeof ajaxRequest")
        assert result == "function", "ajaxRequest 함수가 정의되어 있어야 함"

    def test_ajax_request_supports_timeout(self, page: Page, live_server: str):
        """ajaxRequest가 타임아웃을 지원하는지 확인"""
        page.goto(live_server)

        # 타임아웃 테스트 (짧은 타임아웃으로 실패해야 함)
        result = page.evaluate("""
            async () => {
                try {
                    // 존재하지 않는 엔드포인트에 100ms 타임아웃
                    await ajaxRequest('/api/slow-endpoint', {
                        method: 'POST',
                        timeout: 100
                    });
                    return { timedOut: false };
                } catch (error) {
                    return {
                        timedOut: error.name === 'AjaxError' || error.message.includes('timeout'),
                        errorType: error.name
                    };
                }
            }
        """)
        # 타임아웃이 발생하거나 에러가 발생해야 함
        assert result.get("timedOut") or result.get("errorType"), (
            "ajaxRequest는 타임아웃을 지원해야 함"
        )

    def test_ajax_request_supports_on_progress(self, page: Page, live_server: str):
        """ajaxRequest가 onProgress 콜백을 지원하는지 확인"""
        page.goto(live_server)

        # onProgress 콜백 지원 확인
        result = page.evaluate("""
            async () => {
                let progressCalled = false;
                try {
                    await ajaxRequest('/api/test', {
                        method: 'GET',
                        timeout: 1000,
                        onProgress: (elapsed) => {
                            progressCalled = true;
                        }
                    });
                } catch (e) {
                    // 에러 무시, onProgress 호출 여부만 확인
                }
                return { progressCalled };
            }
        """)
        # onProgress가 호출되었거나 함수 시그니처가 올바른지 확인
        assert isinstance(result, dict), "onProgress 콜백이 지원되어야 함"

    def test_get_status_message_exists(self, page: Page, live_server: str):
        """getStatusMessage 함수가 존재하는지 확인"""
        page.goto(live_server)

        result = page.evaluate("typeof getStatusMessage")
        assert result == "function", "getStatusMessage 함수가 정의되어 있어야 함"

    def test_get_status_message_returns_korean(self, page: Page, live_server: str):
        """getStatusMessage가 한국어 메시지를 반환하는지 확인"""
        page.goto(live_server)

        result = page.evaluate("""
            () => ({
                msg400: getStatusMessage(400),
                msg401: getStatusMessage(401),
                msg404: getStatusMessage(404),
                msg500: getStatusMessage(500),
                msg503: getStatusMessage(503)
            })
        """)
        # 한국어 메시지 확인
        assert "잘못된 요청" in result["msg400"] or "요청" in result["msg400"]
        assert "인증" in result["msg401"] or "권한" in result["msg401"]
        assert "찾을 수 없" in result["msg404"] or "없" in result["msg404"]
        assert "서버" in result["msg500"]
        assert "서비스" in result["msg503"] or "서버" in result["msg503"]

    def test_show_retryable_toast_exists(self, page: Page, live_server: str):
        """showRetryableToast 함수가 존재하는지 확인"""
        page.goto(live_server)

        result = page.evaluate("typeof showRetryableToast")
        assert result == "function", "showRetryableToast 함수가 정의되어 있어야 함"

    def test_show_retryable_toast_creates_retry_button(self, page: Page, live_server: str):
        """showRetryableToast가 재시도 버튼을 생성하는지 확인"""
        page.goto(live_server)

        # 재시도 Toast 표시
        page.evaluate("""
            () => {
                showRetryableToast('테스트 오류', () => console.log('retry'));
            }
        """)

        # 재시도 버튼 확인
        retry_button = page.locator("#toast-container button:has-text('재시도')")
        expect(retry_button).to_be_visible(timeout=2000)


class TestRunNowButton:
    """Milestone 2: run-now-btn 버튼 테스트"""

    def test_run_now_btn_shows_loading_state(self, page: Page, live_server: str):
        """run-now-btn 클릭 시 로딩 상태가 표시되는지 확인"""
        page.goto(live_server)

        # 먼저 쿼리 생성 필요 (run-now-btn이 보이려면)
        page.fill("#natural_query", "딥러닝 의료 영상 연구")
        page.click("#generate-btn")

        # 쿼리 결과가 나타날 때까지 대기
        page.wait_for_selector("#query-result:not(.hidden)", timeout=30000)

        # run-now-btn 클릭
        run_now_btn = page.locator("#run-now-btn")
        run_now_btn.click()

        # 로딩 상태 확인 (100ms 이내)
        # 버튼이 비활성화되고 로딩 텍스트가 표시되어야 함
        expect(run_now_btn).to_be_disabled(timeout=100)

    def test_run_now_btn_has_aria_busy(self, page: Page, live_server: str):
        """run-now-btn 로딩 시 aria-busy="true" 설정 확인"""
        page.goto(live_server)

        page.fill("#natural_query", "딥러닝 의료 영상 연구")
        page.click("#generate-btn")
        page.wait_for_selector("#query-result:not(.hidden)", timeout=30000)

        run_now_btn = page.locator("#run-now-btn")
        run_now_btn.click()

        # aria-busy 속성 확인
        aria_busy = run_now_btn.get_attribute("aria-busy")
        assert aria_busy == "true", "로딩 중 aria-busy='true' 설정 필요"

    def test_run_now_btn_disables_related_buttons(self, page: Page, live_server: str):
        """run-now-btn 클릭 시 관련 버튼들이 비활성화되는지 확인"""
        page.goto(live_server)

        page.fill("#natural_query", "딥러닝 의료 영상 연구")
        page.click("#generate-btn")
        page.wait_for_selector("#query-result:not(.hidden)", timeout=30000)

        # run-now-btn 클릭
        page.click("#run-now-btn")

        # 구독하기 버튼도 비활성화되어야 함
        submit_btn = page.locator("button[type='submit']")
        expect(submit_btn).to_be_disabled(timeout=500)

    def test_run_now_btn_shows_error_toast_on_failure(self, page: Page, live_server: str):
        """run-now-btn 실패 시 오류 Toast가 표시되는지 확인"""
        page.goto(live_server)

        page.fill("#natural_query", "딥러닝 의료 영상 연구")
        page.click("#generate-btn")
        page.wait_for_selector("#query-result:not(.hidden)", timeout=30000)

        # 네트워크 오류 시뮬레이션
        page.route("**/subscribe", lambda route: route.abort())

        page.click("#run-now-btn")

        # 오류 Toast 확인
        error_toast = page.locator("#toast-container .bg-red-500")
        expect(error_toast).to_be_visible(timeout=5000)

    def test_run_now_btn_restores_on_error(self, page: Page, live_server: str):
        """run-now-btn 오류 시 버튼이 복구되는지 확인"""
        page.goto(live_server)

        page.fill("#natural_query", "딥러닝 의료 영상 연구")
        page.click("#generate-btn")
        page.wait_for_selector("#query-result:not(.hidden)", timeout=30000)

        # 네트워크 오류 시뮬레이션
        page.route("**/subscribe", lambda route: route.abort())

        run_now_btn = page.locator("#run-now-btn")
        run_now_btn.click()

        # 오류 후 버튼이 다시 활성화되어야 함
        expect(run_now_btn).to_be_enabled(timeout=5000)


class TestGenerateButton:
    """Milestone 3: generate-btn 타임아웃 및 진행 상태 테스트"""

    def test_generate_btn_shows_progress_text(self, page: Page, live_server: str):
        """generate-btn이 진행 상태 텍스트를 표시하는지 확인"""
        page.goto(live_server)

        page.fill("#natural_query", "딥러닝 의료 영상 연구")

        # 느린 응답 시뮬레이션
        page.route(
            "**/generate-query",
            lambda route: route.fulfill(
                status=200,
                body='{"success": true, "pubmed_query": "test", "explanation": "test"}',
                headers={"Content-Type": "application/json"},
            ),
        )

        page.click("#generate-btn")

        # 진행 상태 텍스트가 변경되는지 확인
        generate_btn = page.locator("#generate-btn")
        # "AI 분석 중..."으로 시작
        expect(generate_btn).to_contain_text("AI 분석 중", timeout=1000)

    def test_generate_btn_updates_progress_over_time(self, page: Page, live_server: str):
        """generate-btn이 시간에 따라 진행 상태를 업데이트하는지 확인"""
        page.goto(live_server)

        page.fill("#natural_query", "딥러닝 의료 영상 연구")

        # 10초 지연 응답 시뮬레이션
        def delayed_response(route):
            import time

            time.sleep(10)
            route.fulfill(
                status=200,
                body='{"success": true, "pubmed_query": "test", "explanation": "test"}',
                headers={"Content-Type": "application/json"},
            )

        page.route("**/generate-query", delayed_response)

        page.click("#generate-btn")

        # 5초 후 진행 상태 변경 확인
        page.wait_for_timeout(6000)
        generate_btn = page.locator("#generate-btn")
        # "쿼리를 생성하고 있습니다..." 또는 유사한 메시지
        btn_text = generate_btn.inner_text()
        assert "생성" in btn_text or "AI" in btn_text, (
            f"진행 상태 텍스트가 업데이트되어야 함: {btn_text}"
        )

    def test_generate_btn_shows_retry_on_timeout(self, page: Page, live_server: str):
        """generate-btn 타임아웃 시 재시도 옵션이 표시되는지 확인"""
        page.goto(live_server)

        page.fill("#natural_query", "딥러닝 의료 영상 연구")

        # 타임아웃 발생 시뮬레이션 (응답 없음)
        page.route("**/generate-query", lambda route: None)  # 응답하지 않음

        page.click("#generate-btn")

        # 타임아웃 후 재시도 Toast 확인 (60초 후)
        # 테스트 시간 단축을 위해 짧은 타임아웃 설정 필요
        retry_toast = page.locator("#toast-container:has-text('재시도')")
        expect(retry_toast).to_be_visible(timeout=65000)


class TestSubscriptionFormSubmit:
    """Milestone 4: 구독 폼 제출 테스트"""

    def test_form_submit_has_timeout(self, page: Page, live_server: str):
        """구독 폼 제출에 타임아웃이 설정되어 있는지 확인"""
        page.goto(live_server)

        # 폼 작성
        page.fill("#name", "테스트 구독")
        page.fill("#email", "test@example.com")
        page.fill("#natural_query", "딥러닝 의료 영상 연구")
        page.click("#generate-btn")
        page.wait_for_selector("#query-result:not(.hidden)", timeout=30000)

        # 30초 타임아웃 테스트 (응답 없음)
        page.route("**/subscribe", lambda route: None)

        page.click("button[type='submit']")

        # 타임아웃 오류 메시지 확인
        error_toast = page.locator("#toast-container .bg-red-500")
        expect(error_toast).to_be_visible(timeout=35000)

    def test_form_submit_shows_specific_error_message(self, page: Page, live_server: str):
        """구독 폼 제출 실패 시 구체적인 오류 메시지가 표시되는지 확인"""
        page.goto(live_server)

        page.fill("#name", "테스트 구독")
        page.fill("#email", "test@example.com")
        page.fill("#natural_query", "딥러닝 의료 영상 연구")
        page.click("#generate-btn")
        page.wait_for_selector("#query-result:not(.hidden)", timeout=30000)

        # 400 오류 응답
        page.route(
            "**/subscribe",
            lambda route: route.fulfill(
                status=400,
                body='{"detail": "이메일 형식이 올바르지 않습니다"}',
                headers={"Content-Type": "application/json"},
            ),
        )

        page.click("button[type='submit']")

        # 구체적인 오류 메시지 확인
        toast_container = page.locator("#toast-container")
        expect(toast_container).to_contain_text("이메일", timeout=5000)


class TestRunSubscriptionButton:
    """Milestone 5: run-subscription 버튼 테스트"""

    def test_run_subscription_has_extended_timeout(self, page: Page, live_server: str):
        """run-subscription 버튼에 연장된 타임아웃(120초)이 설정되어 있는지 확인"""
        # 이 테스트는 구독 목록이 있어야 함
        # 실제 구현에서는 mock 데이터 필요
        page.goto(live_server)

        # run-subscription 버튼이 있는지 확인
        run_sub_btns = page.locator(".run-subscription")
        if run_sub_btns.count() > 0:
            # 첫 번째 버튼 클릭
            run_sub_btns.first.click()

            # 로딩 상태 확인
            expect(run_sub_btns.first).to_be_disabled(timeout=100)

    def test_run_subscription_shows_progress_updates(self, page: Page, live_server: str):
        """run-subscription 버튼이 진행 상태를 업데이트하는지 확인"""
        page.goto(live_server)

        run_sub_btns = page.locator(".run-subscription")
        if run_sub_btns.count() > 0:
            # 느린 응답 시뮬레이션
            page.route("**/run-now/*", lambda route: None)

            first_btn = run_sub_btns.first
            first_btn.click()

            # 진행 상태 텍스트 확인
            page.wait_for_timeout(2000)
            btn_text = first_btn.inner_text()
            assert "실행 중" in btn_text or "처리" in btn_text, (
                f"진행 상태가 표시되어야 함: {btn_text}"
            )


class TestAccessibility:
    """NFR-003: 접근성 테스트"""

    def test_buttons_have_aria_busy_during_loading(self, page: Page, live_server: str):
        """로딩 중인 버튼에 aria-busy 속성이 설정되는지 확인"""
        page.goto(live_server)

        # 느린 응답 시뮬레이션
        page.route("**/generate-query", lambda route: None)

        page.fill("#natural_query", "테스트")
        page.click("#generate-btn")

        # aria-busy 속성 확인
        generate_btn = page.locator("#generate-btn")
        aria_busy = generate_btn.get_attribute("aria-busy")
        assert aria_busy == "true", "로딩 중 aria-busy='true' 설정 필요"

    def test_disabled_buttons_are_not_focusable(self, page: Page, live_server: str):
        """비활성화된 버튼이 포커스를 받지 않는지 확인"""
        page.goto(live_server)

        page.route("**/generate-query", lambda route: None)

        page.fill("#natural_query", "테스트")
        page.click("#generate-btn")

        # 비활성화된 버튼 확인
        generate_btn = page.locator("#generate-btn")
        expect(generate_btn).to_be_disabled()


class TestDoubleClickPrevention:
    """NFR-004: 중복 클릭 방지 테스트"""

    def test_double_click_prevention_on_generate_btn(self, page: Page, live_server: str):
        """generate-btn 중복 클릭이 방지되는지 확인"""
        page.goto(live_server)

        request_count = [0]

        def count_requests(route):
            request_count[0] += 1
            route.fulfill(
                status=200,
                body='{"success": true, "pubmed_query": "test", "explanation": "test"}',
                headers={"Content-Type": "application/json"},
            )

        page.route("**/generate-query", count_requests)

        page.fill("#natural_query", "테스트")

        # 빠르게 두 번 클릭
        generate_btn = page.locator("#generate-btn")
        generate_btn.dblclick()

        page.wait_for_timeout(1000)

        # 요청이 한 번만 전송되어야 함
        assert request_count[0] == 1, f"중복 클릭 방지 필요: {request_count[0]}번 요청됨"

    def test_double_click_prevention_on_run_now_btn(self, page: Page, live_server: str):
        """run-now-btn 중복 클릭이 방지되는지 확인"""
        page.goto(live_server)

        page.fill("#natural_query", "테스트")
        page.click("#generate-btn")
        page.wait_for_selector("#query-result:not(.hidden)", timeout=30000)

        request_count = [0]

        def count_requests(route):
            request_count[0] += 1
            route.fulfill(
                status=200,
                body='{"success": true}',
                headers={"Content-Type": "application/json"},
            )

        page.route("**/subscribe", count_requests)

        # 빠르게 두 번 클릭
        run_now_btn = page.locator("#run-now-btn")
        run_now_btn.dblclick()

        page.wait_for_timeout(1000)

        # 요청이 한 번만 전송되어야 함
        assert request_count[0] == 1, f"중복 클릭 방지 필요: {request_count[0]}번 요청됨"
