# SPEC-RUNNOW-FIX-001: 인수 조건

## 개요

이 문서는 "즉시 실행" 버튼 오류 수정에 대한 인수 조건을 Gherkin 형식(Given-When-Then)으로 정의합니다.

**SPEC 참조**: [SPEC-RUNNOW-FIX-001](./spec.md)
**구현 계획**: [plan.md](./plan.md)

---

## 시나리오 1: "즉시 실행" 버튼이 JSON 응답을 정상적으로 수신한다

**기능**: FR-001 (ajaxRequest Accept 헤더 수정)

```gherkin
Feature: AJAX 요청 Accept 헤더

  Scenario: ajaxRequest가 모든 요청에 Accept 헤더를 포함한다
    Given 사용자가 메인 페이지에 접속해 있다
    And 자연어 검색 요청을 입력했다
    And AI 쿼리 생성이 완료되었다

    When 사용자가 "즉시 실행" 버튼을 클릭한다

    Then 서버로 전송되는 요청에 "Accept: application/json" 헤더가 포함된다
    And 서버는 JSON 형식으로 응답한다
    And 브라우저 콘솔에 "Unexpected token '<'" 오류가 발생하지 않는다
```

**검증 방법**:
- 브라우저 개발자 도구 네트워크 탭에서 Request Headers 확인
- 응답 Content-Type이 `application/json`인지 확인
- 콘솔에 JSON 파싱 오류 없음 확인

---

## 시나리오 2: "즉시 실행"이 구독을 생성하지 않는다

**기능**: FR-002 (일회성 검색 엔드포인트), FR-003 (버튼 핸들러 수정)

```gherkin
Feature: 일회성 검색 기능

  Background:
    Given 현재 구독 수가 N개이다
    And 데이터베이스의 Article 테이블 레코드 수가 M개이다

  Scenario: "즉시 실행" 버튼은 구독 목록에 항목을 추가하지 않는다
    Given 사용자가 메인 페이지에 접속해 있다
    And 구독 이름을 "테스트 구독"으로 입력했다
    And 이메일을 "test@example.com"으로 입력했다
    And 검색 요청을 "AI 논문 검색"으로 입력했다
    And AI 쿼리 생성이 완료되었다

    When 사용자가 "즉시 실행" 버튼을 클릭한다
    And 검색이 완료될 때까지 대기한다

    Then 검색 결과가 모달 창에 표시된다
    And 구독 목록의 항목 수는 여전히 N개이다
    And 데이터베이스의 Subscription 테이블에 새 레코드가 생성되지 않는다
    And 데이터베이스의 Article 테이블 레코드 수는 여전히 M개이다
    And 페이지가 리로드되지 않는다
```

**검증 방법**:
- 버튼 클릭 전후 구독 카드 수 비교
- 데이터베이스 직접 조회로 레코드 수 확인
- 브라우저 URL 변경 없음 확인

---

## 시나리오 3: "구독하기" 버튼은 정상적으로 구독을 생성한다

**기능**: 기존 기능 회귀 방지

```gherkin
Feature: 구독 생성 기능

  Scenario: "구독하기" 버튼이 새 구독을 정상적으로 생성한다
    Given 사용자가 메인 페이지에 접속해 있다
    And 현재 구독 수가 N개이다
    And 구독 이름을 "신규 구독"으로 입력했다
    And 이메일을 "user@example.com"으로 입력했다
    And 검색 요청을 "심장 질환 연구"로 입력했다
    And AI 쿼리 생성이 완료되었다

    When 사용자가 "구독하기" 버튼을 클릭한다
    And 처리가 완료될 때까지 대기한다

    Then 페이지가 리로드된다
    And 구독 목록에 "신규 구독" 항목이 표시된다
    And 구독 목록의 항목 수가 N+1개이다
    And 데이터베이스의 Subscription 테이블에 새 레코드가 생성된다
```

**검증 방법**:
- 페이지 리로드 후 구독 목록 확인
- 데이터베이스 조회로 신규 레코드 확인

---

## 시나리오 4: /search-once 엔드포인트가 JSON 응답을 반환한다

**기능**: FR-002 (일회성 검색 엔드포인트)

```gherkin
Feature: /search-once API 엔드포인트

  Scenario: 유효한 쿼리로 검색 시 논문 목록 반환
    Given PubMed API가 정상 동작한다

    When POST 요청을 "/search-once"에 전송한다
    And 요청 본문에 pubmed_query="deep learning radiology"가 포함된다
    And 요청 본문에 max_results=5가 포함된다

    Then 응답 상태 코드는 200이다
    And 응답 Content-Type은 "application/json"이다
    And 응답 본문에 "success": true가 포함된다
    And 응답 본문에 "count" 필드가 포함된다
    And 응답 본문에 "articles" 배열이 포함된다
    And 각 article 객체는 pmid, title, authors, journal, url 필드를 포함한다

  Scenario: 검색 결과가 없을 때 빈 배열 반환
    Given PubMed API가 정상 동작한다

    When POST 요청을 "/search-once"에 전송한다
    And 요청 본문에 존재하지 않는 쿼리가 포함된다

    Then 응답 상태 코드는 200이다
    And 응답 본문에 "success": true가 포함된다
    And 응답 본문에 "count": 0이 포함된다
    And 응답 본문에 "articles": []가 포함된다

  Scenario: 쿼리 파라미터 누락 시 에러 반환
    When POST 요청을 "/search-once"에 전송한다
    And 요청 본문에 pubmed_query가 포함되지 않는다

    Then 응답 상태 코드는 422이다
    And 응답 본문에 에러 메시지가 포함된다
```

**검증 방법**:
- pytest를 사용한 API 테스트
- curl 또는 httpie를 사용한 수동 테스트

---

## 시나리오 5: 모달에 검색 결과가 올바르게 표시된다

**기능**: FR-003 (버튼 핸들러 수정)

```gherkin
Feature: 검색 결과 모달 표시

  Scenario: 검색 결과가 있을 때 모달에 논문 목록 표시
    Given 사용자가 PubMed 쿼리를 생성했다
    And 해당 쿼리로 5건의 논문이 검색 가능하다

    When 사용자가 "즉시 실행" 버튼을 클릭한다
    And 검색이 완료된다

    Then 모달 창이 화면에 표시된다
    And 모달 제목에 "검색 결과 (5건)"이 표시된다
    And 모달 본문에 5개의 논문 카드가 표시된다
    And 각 논문 카드에는 제목, 저자, 저널명이 표시된다
    And 각 논문 카드에는 PubMed 링크가 포함된다

  Scenario: 검색 결과가 없을 때 안내 메시지 표시
    Given 사용자가 PubMed 쿼리를 생성했다
    And 해당 쿼리로 검색되는 논문이 없다

    When 사용자가 "즉시 실행" 버튼을 클릭한다
    And 검색이 완료된다

    Then 모달 창이 화면에 표시된다
    And 모달 제목에 "검색 결과 (0건)"이 표시된다
    And 모달 본문에 "검색 결과가 없습니다" 메시지가 표시된다
```

**검증 방법**:
- 수동 UI 테스트
- Playwright/Puppeteer 자동화 테스트 (선택)

---

## 시나리오 6: 에러 발생 시 사용자 친화적 메시지 표시

**기능**: NFR-001 (에러 처리)

```gherkin
Feature: 에러 처리

  Scenario: 네트워크 오류 시 재시도 옵션 제공
    Given 사용자가 PubMed 쿼리를 생성했다
    And 네트워크 연결이 불안정하다

    When 사용자가 "즉시 실행" 버튼을 클릭한다
    And 요청이 타임아웃된다

    Then 토스트 알림이 표시된다
    And 토스트 메시지는 "요청 시간이 초과되었습니다"를 포함한다
    And 토스트에 "재시도" 버튼이 표시된다
    And 브라우저 콘솔에 기술적 에러 메시지가 표시되지 않는다

  Scenario: 서버 오류 시 사용자 친화적 메시지 표시
    Given 사용자가 PubMed 쿼리를 생성했다
    And PubMed API가 일시적으로 불가용하다

    When 사용자가 "즉시 실행" 버튼을 클릭한다

    Then 토스트 알림이 표시된다
    And 토스트 메시지는 한국어로 된 오류 설명을 포함한다
    And "Unexpected token '<'" 같은 기술적 메시지가 표시되지 않는다
```

**검증 방법**:
- 네트워크 쓰로틀링으로 타임아웃 시뮬레이션
- 백엔드 모킹으로 서버 오류 시뮬레이션

---

## 시나리오 7: 로딩 상태가 올바르게 표시된다

**기능**: UX 개선

```gherkin
Feature: 로딩 상태 표시

  Scenario: "즉시 실행" 버튼 클릭 시 로딩 상태 표시
    Given 사용자가 PubMed 쿼리를 생성했다

    When 사용자가 "즉시 실행" 버튼을 클릭한다

    Then 버튼에 스피너 아이콘이 표시된다
    And 버튼 텍스트가 "논문 검색 중..."으로 변경된다
    And 버튼이 비활성화된다
    And 검색 완료 후 버튼이 원래 상태로 복원된다

  Scenario: 검색 중 진행 상태 메시지 업데이트
    Given 사용자가 "즉시 실행" 버튼을 클릭했다
    And 검색이 5초 이상 소요된다

    When 5초가 경과한다

    Then 버튼 텍스트가 "PubMed에서 논문을 가져오고 있습니다..."로 변경된다
```

**검증 방법**:
- 수동 UI 테스트
- 네트워크 쓰로틀링으로 지연 시뮬레이션

---

## 품질 게이트

### 필수 조건 (Definition of Done)

| 항목 | 조건 | 상태 |
|------|------|------|
| FR-001 | ajaxRequest에 Accept 헤더 추가됨 | Pending |
| FR-002 | /search-once 엔드포인트 구현됨 | Pending |
| FR-003 | "즉시 실행" 버튼이 /search-once 호출함 | Pending |
| 회귀 방지 | 기존 "구독하기" 기능 정상 동작 | Pending |
| 에러 처리 | 기술적 에러 메시지 노출 안 됨 | Pending |
| 테스트 | 주요 시나리오에 대한 테스트 통과 | Pending |

### 테스트 커버리지 목표

- 단위 테스트: /search-once 엔드포인트 핵심 로직
- 통합 테스트: 전체 검색 흐름
- UI 테스트: 주요 시나리오 수동 검증

---

## 검증 방법

### 자동화 테스트 예시

```python
# tests/test_search_once.py

import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_search_once_returns_json():
    """시나리오 4: /search-once가 JSON 응답 반환"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/search-once",
            data={"pubmed_query": "deep learning", "max_results": "5"}
        )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"

    data = response.json()
    assert data["success"] is True
    assert "count" in data
    assert "articles" in data

@pytest.mark.asyncio
async def test_search_once_does_not_create_subscription():
    """시나리오 2: /search-once가 구독을 생성하지 않음"""
    # 사전 조건: 구독 수 확인
    initial_count = await get_subscription_count()

    async with AsyncClient(app=app, base_url="http://test") as client:
        await client.post(
            "/search-once",
            data={"pubmed_query": "test query"}
        )

    # 사후 조건: 구독 수 동일
    final_count = await get_subscription_count()
    assert initial_count == final_count
```

### 수동 테스트 체크리스트

| 테스트 항목 | 예상 결과 | 통과 |
|------------|----------|------|
| "즉시 실행" 클릭 후 모달 표시 | 모달에 검색 결과 표시 | [ ] |
| "즉시 실행" 클릭 후 구독 목록 확인 | 신규 항목 없음 | [ ] |
| "구독하기" 클릭 후 구독 목록 확인 | 신규 항목 추가됨 | [ ] |
| 네트워크 탭에서 Accept 헤더 확인 | application/json 포함 | [ ] |
| 콘솔에서 JSON 파싱 오류 확인 | 오류 없음 | [ ] |

---

## 추적성

```
[SPEC-RUNNOW-FIX-001]
[AC-001][AC-002][AC-003][AC-004][AC-005][AC-006][AC-007]
```

---

## 변경 이력

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0 | 2026-01-13 | workflow-spec | 초기 인수 조건 작성 |
