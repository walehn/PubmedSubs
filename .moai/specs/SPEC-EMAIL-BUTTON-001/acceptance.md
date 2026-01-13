# SPEC-EMAIL-BUTTON-001: 인수 기준

## 메타데이터

| 항목 | 값 |
|------|------|
| SPEC ID | SPEC-EMAIL-BUTTON-001 |
| 제목 | 일회성 이메일 발송 버튼 추가 |
| 상태 | Planned |

---

## 1. 인수 기준 개요

이 문서는 SPEC-EMAIL-BUTTON-001 기능의 완료를 검증하기 위한 인수 기준을 정의합니다.
모든 시나리오가 통과해야 기능이 완료된 것으로 간주됩니다.

---

## 2. Given-When-Then 시나리오

### AC-001: 이메일 발송 버튼 표시

```gherkin
Feature: 이메일 발송 버튼 표시

  Scenario: 쿼리 생성 후 이메일 발송 버튼 표시
    Given 사용자가 메인 페이지에 접속한다
    And 자연어 검색 요청을 입력한다
    When "AI 쿼리 생성" 버튼을 클릭하여 PubMed 쿼리를 생성한다
    Then 쿼리 결과 영역이 표시된다
    And "이메일 발송" 버튼이 "즉시 실행" 버튼 옆에 표시된다
    And "이메일 발송" 버튼이 활성화 상태이다
```

### AC-002: 이메일 입력 필수 검증

```gherkin
Feature: 이메일 입력 검증

  Scenario: 이메일 미입력 시 경고 표시
    Given 사용자가 PubMed 쿼리를 생성한 상태이다
    And 이메일 입력 필드가 비어있다
    When "이메일 발송" 버튼을 클릭한다
    Then "이메일 주소를 입력해주세요" 경고 토스트가 표시된다
    And API 요청이 발생하지 않는다

  Scenario: 유효하지 않은 이메일 형식 경고
    Given 사용자가 PubMed 쿼리를 생성한 상태이다
    And 이메일 필드에 "invalid-email" 입력
    When "이메일 발송" 버튼을 클릭한다
    Then "유효한 이메일 주소를 입력해주세요" 경고 토스트가 표시된다
```

### AC-003: 정상적인 이메일 발송

```gherkin
Feature: 이메일 발송 성공

  Scenario: 검색 결과를 이메일로 발송
    Given 사용자가 PubMed 쿼리를 생성한 상태이다
    And 이메일 필드에 "test@example.com" 입력
    And 검색 이름에 "테스트 검색" 입력
    When "이메일 발송" 버튼을 클릭한다
    Then 로딩 상태가 표시된다
    And "검색 중..." 진행 메시지가 표시된다
    And "이메일 발송 중..." 진행 메시지로 변경된다
    And "이메일이 발송되었습니다!" 성공 토스트가 표시된다
    And 검색된 논문 목록이 모달에 표시된다

  Scenario: 구독이 생성되지 않음
    Given 이메일 발송이 성공적으로 완료되었다
    When 현재 구독 목록을 확인한다
    Then 새로운 구독이 추가되지 않았다
```

### AC-004: 로딩 상태 및 중복 클릭 방지

```gherkin
Feature: 로딩 상태 관리

  Scenario: 발송 중 버튼 비활성화
    Given 사용자가 "이메일 발송" 버튼을 클릭한다
    When API 요청이 진행 중이다
    Then "이메일 발송" 버튼이 비활성화된다
    And "즉시 실행" 버튼이 비활성화된다
    And "구독하기" 버튼이 비활성화된다
    And 스피너 아이콘이 표시된다

  Scenario: 발송 완료 후 버튼 활성화
    Given API 요청이 완료되었다
    Then 모든 버튼이 다시 활성화된다
```

### AC-005: 에러 처리

```gherkin
Feature: 에러 처리

  Scenario: 검색 결과 없음
    Given 검색 결과가 없는 쿼리를 사용한다
    When "이메일 발송" 버튼을 클릭한다
    Then "검색 결과가 없습니다" 경고 토스트가 표시된다

  Scenario: Gmail API 오류
    Given Gmail API에 오류가 발생한다
    When "이메일 발송" 버튼을 클릭한다
    Then "이메일 발송에 실패했습니다" 에러 토스트가 표시된다

  Scenario: 타임아웃 시 재시도 옵션
    Given API 요청이 120초 이상 소요된다
    When 타임아웃이 발생한다
    Then "이메일 발송에 시간이 오래 걸리고 있습니다" 메시지가 표시된다
    And "다시 시도" 버튼이 표시된다
```

### AC-006: API 엔드포인트 동작

```gherkin
Feature: /send-email-once API

  Scenario: 성공 응답
    Given 유효한 email과 pubmed_query가 전달된다
    When POST /send-email-once 요청을 보낸다
    Then 상태 코드 200이 반환된다
    And 응답에 success: true가 포함된다
    And 응답에 articles_count가 포함된다
    And 응답에 articles 배열이 포함된다

  Scenario: 이메일 누락 시 에러
    Given email 파라미터가 누락된다
    When POST /send-email-once 요청을 보낸다
    Then 상태 코드 400이 반환된다
    And 에러 메시지가 포함된다

  Scenario: 쿼리 누락 시 에러
    Given pubmed_query 파라미터가 누락된다
    When POST /send-email-once 요청을 보낸다
    Then 상태 코드 400이 반환된다
```

---

## 3. 품질 게이트

### 테스트 커버리지

| 항목 | 기준 |
|------|------|
| 단위 테스트 커버리지 | 85% 이상 |
| 통합 테스트 | 모든 AC 시나리오 커버 |
| E2E 테스트 | 핵심 플로우 커버 |

### 코드 품질

| 항목 | 기준 |
|------|------|
| Ruff 린트 | 에러 0개 |
| 타입 힌트 | 모든 함수에 적용 |
| 문서화 | 공개 함수에 docstring 포함 |

### 성능 기준

| 항목 | 기준 |
|------|------|
| API 응답 시간 | 120초 이내 (AI 번역 포함) |
| UI 반응 시간 | 100ms 이내 |

---

## 4. 테스트 케이스

### 단위 테스트

```python
# tests/test_routes.py

class TestSendEmailOnce:
    """이메일 발송 엔드포인트 테스트"""

    async def test_send_email_once_success(self, client, mocker):
        """정상 발송 테스트"""
        # Given
        mocker.patch("pubmed_subs.services.email_service.EmailService.send_articles", return_value=True)
        mocker.patch("pubmed_subs.services.pubmed_service.PubMedService.search", return_value=[...])

        # When
        response = await client.post("/send-email-once", data={
            "email": "test@example.com",
            "pubmed_query": "cancer[mh]",
            "name": "테스트"
        })

        # Then
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "articles_count" in data

    async def test_send_email_once_missing_email(self, client):
        """이메일 누락 테스트"""
        response = await client.post("/send-email-once", data={
            "pubmed_query": "cancer[mh]"
        })
        assert response.status_code == 400

    async def test_send_email_once_missing_query(self, client):
        """쿼리 누락 테스트"""
        response = await client.post("/send-email-once", data={
            "email": "test@example.com"
        })
        assert response.status_code == 400

    async def test_send_email_once_invalid_email(self, client):
        """유효하지 않은 이메일 테스트"""
        response = await client.post("/send-email-once", data={
            "email": "invalid-email",
            "pubmed_query": "cancer[mh]"
        })
        assert response.status_code == 400

    async def test_send_email_once_no_results(self, client, mocker):
        """검색 결과 없음 테스트"""
        mocker.patch("pubmed_subs.services.pubmed_service.PubMedService.search", return_value=[])

        response = await client.post("/send-email-once", data={
            "email": "test@example.com",
            "pubmed_query": "xyznonexistent[mh]"
        })
        assert response.status_code == 404

    async def test_send_email_once_gmail_error(self, client, mocker):
        """Gmail API 오류 테스트"""
        mocker.patch("pubmed_subs.services.email_service.EmailService.send_articles", return_value=False)
        mocker.patch("pubmed_subs.services.pubmed_service.PubMedService.search", return_value=[...])

        response = await client.post("/send-email-once", data={
            "email": "test@example.com",
            "pubmed_query": "cancer[mh]"
        })
        assert response.status_code == 500

    async def test_send_email_once_no_subscription_created(self, client, mocker, db_session):
        """구독 미생성 테스트"""
        initial_count = await db_session.execute(select(func.count(Subscription.id)))

        mocker.patch("pubmed_subs.services.email_service.EmailService.send_articles", return_value=True)
        mocker.patch("pubmed_subs.services.pubmed_service.PubMedService.search", return_value=[...])

        await client.post("/send-email-once", data={
            "email": "test@example.com",
            "pubmed_query": "cancer[mh]"
        })

        final_count = await db_session.execute(select(func.count(Subscription.id)))
        assert initial_count == final_count
```

---

## 5. Definition of Done (완료 정의)

### 기능 완료 조건

- [ ] `/send-email-once` 엔드포인트 구현 완료
- [ ] UI에 "이메일 발송" 버튼 추가 완료
- [ ] 모든 AC 시나리오 테스트 통과
- [ ] 테스트 커버리지 85% 이상
- [ ] Ruff 린트 에러 0개
- [ ] 코드 리뷰 완료

### 문서화 완료 조건

- [ ] API 엔드포인트 문서화
- [ ] 코드 내 docstring 작성

### 배포 완료 조건

- [ ] 로컬 환경 테스트 완료
- [ ] Gmail API 연동 테스트 완료

---

## 6. 추적성

| 인수 기준 | 관련 요구사항 | 마일스톤 |
|-----------|---------------|----------|
| AC-001 | REQ-001, REQ-002 | Milestone 2 |
| AC-002 | REQ-003 | Milestone 2 |
| AC-003 | REQ-004, REQ-006, REQ-007 | Milestone 1, 2 |
| AC-004 | REQ-005 | Milestone 2 |
| AC-005 | NFR-001, NFR-002 | Milestone 4 |
| AC-006 | REQ-004, REQ-007 | Milestone 1, 3 |

---

## 7. 관련 문서

- [spec.md](./spec.md): 상세 명세
- [plan.md](./plan.md): 구현 계획
