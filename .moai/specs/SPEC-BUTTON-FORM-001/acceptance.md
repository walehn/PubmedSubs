# SPEC-BUTTON-FORM-001: 인수 조건 (Acceptance Criteria)

---
spec_id: SPEC-BUTTON-FORM-001
document_type: acceptance
created: 2025-01-13
author: walehn
---

## 1. 테스트 시나리오 (Test Scenarios)

### 1.1 비활성화 버튼 AJAX 전환

#### TC-001: 활성 구독 비활성화 성공

```gherkin
Feature: 구독 비활성화
  사용자가 활성 상태의 구독을 비활성화할 수 있다

  Scenario: 활성 구독 비활성화 성공
    Given 활성 상태(is_active=True)의 구독 "AI 논문 알림"이 존재한다
    And 사용자가 메인 페이지에 접속해 있다
    When 사용자가 해당 구독 카드의 "비활성화" 버튼을 클릭한다
    Then 버튼에 로딩 상태가 표시된다
    And POST 요청이 "/cancel/{subscription_id}"로 전송된다
    And 요청 헤더에 "Accept: application/json"이 포함된다
    And 서버가 {"success": true, "message": "구독이 비활성화되었습니다"} 응답을 반환한다
    And 페이지가 새로고침되지 않는다
    And 해당 카드의 상태 배지가 "활성" 에서 "비활성"으로 변경된다
    And 해당 카드에 opacity-60 클래스가 추가된다
    And "비활성화" 버튼이 "활성화" 버튼으로 교체된다
    And "구독이 비활성화되었습니다" Toast 알림이 표시된다
    And 스크롤 위치가 유지된다
```

#### TC-002: 비활성화 실패 처리

```gherkin
  Scenario: 비활성화 요청 실패 시 에러 처리
    Given 활성 상태의 구독이 존재한다
    And 서버가 일시적으로 오류 상태이다
    When 사용자가 "비활성화" 버튼을 클릭한다
    Then POST 요청이 전송된다
    And 서버가 500 에러를 반환한다
    And "비활성화에 실패했습니다." Toast 에러 알림이 표시된다
    And 카드 상태는 변경되지 않는다
    And 버튼이 원래 상태로 복원된다
```

---

### 1.2 활성화 버튼 AJAX 전환

#### TC-003: 비활성 구독 활성화 성공

```gherkin
Feature: 구독 활성화
  사용자가 비활성 상태의 구독을 다시 활성화할 수 있다

  Scenario: 비활성 구독 활성화 성공
    Given 비활성 상태(is_active=False)의 구독 "의료 영상 연구"가 존재한다
    And 해당 카드에 opacity-60 클래스가 적용되어 있다
    When 사용자가 해당 구독 카드의 "활성화" 버튼을 클릭한다
    Then 버튼에 로딩 상태가 표시된다
    And POST 요청이 "/activate/{subscription_id}"로 전송된다
    And 요청 헤더에 "Accept: application/json"이 포함된다
    And 서버가 {"success": true, "message": "구독이 활성화되었습니다"} 응답을 반환한다
    And 페이지가 새로고침되지 않는다
    And 해당 카드의 상태 배지가 "비활성" 에서 "활성"으로 변경된다
    And 배지에 녹색 pulse 애니메이션이 적용된다
    And 해당 카드에서 opacity-60 클래스가 제거된다
    And "활성화" 버튼이 "비활성화" 버튼으로 교체된다
    And "구독이 활성화되었습니다" Toast 알림이 표시된다
```

#### TC-004: 활성화 실패 처리

```gherkin
  Scenario: 활성화 요청 실패 시 에러 처리
    Given 비활성 상태의 구독이 존재한다
    And 네트워크 연결이 불안정하다
    When 사용자가 "활성화" 버튼을 클릭한다
    Then POST 요청이 전송된다
    And 네트워크 에러가 발생한다
    And "오류가 발생했습니다: [에러 메시지]" Toast 에러 알림이 표시된다
    And 카드 상태는 변경되지 않는다
```

---

### 1.3 삭제 버튼 AJAX 전환

#### TC-005: 삭제 확인 모달 표시

```gherkin
Feature: 구독 삭제
  사용자가 구독을 삭제하기 전에 확인 모달을 통해 재확인한다

  Scenario: 삭제 버튼 클릭 시 확인 모달 표시
    Given 구독 "딥러닝 논문"이 존재한다
    When 사용자가 해당 구독 카드의 "삭제" 버튼을 클릭한다
    Then 삭제 확인 모달이 화면 중앙에 표시된다
    And 모달 배경이 blur 처리된다
    And 모달에 경고 아이콘이 표시된다
    And 모달 메시지에 '"딥러닝 논문" 구독을 정말 삭제하시겠습니까?'가 포함된다
    And "취소" 버튼과 "삭제" 버튼이 표시된다
    And 모달이 애니메이션과 함께 나타난다
```

#### TC-006: 삭제 취소

```gherkin
  Scenario: 삭제 확인 모달에서 취소
    Given 삭제 확인 모달이 표시되어 있다
    When 사용자가 "취소" 버튼을 클릭한다
    Then 모달이 닫힌다
    And 구독이 삭제되지 않는다
    And 카드가 그대로 유지된다

  Scenario: 모달 배경 클릭으로 취소
    Given 삭제 확인 모달이 표시되어 있다
    When 사용자가 모달 외부 영역(배경)을 클릭한다
    Then 모달이 닫힌다
    And 구독이 삭제되지 않는다
```

#### TC-007: 구독 삭제 성공

```gherkin
  Scenario: 구독 삭제 확인 및 성공
    Given 삭제 확인 모달이 표시되어 있다
    And 모달에 구독 ID가 저장되어 있다
    When 사용자가 "삭제" 버튼을 클릭한다
    Then "삭제" 버튼에 로딩 상태가 표시된다
    And POST 요청이 "/delete/{subscription_id}"로 전송된다
    And 요청 헤더에 "Accept: application/json"이 포함된다
    And 서버가 {"success": true, "message": "구독이 삭제되었습니다"} 응답을 반환한다
    And 모달이 닫힌다
    And 해당 구독 카드에 fade-out 애니메이션이 적용된다
    And 카드가 오른쪽으로 슬라이드하며 사라진다
    And 카드 높이가 0으로 줄어든다
    And 카드가 DOM에서 제거된다
    And 구독 개수 배지가 업데이트된다
    And "구독이 삭제되었습니다" Toast 알림이 표시된다
    And 스크롤 위치가 유지된다
```

#### TC-008: 삭제 실패 처리

```gherkin
  Scenario: 삭제 요청 실패 시 에러 처리
    Given 삭제 확인 모달이 표시되어 있다
    When 사용자가 "삭제" 버튼을 클릭한다
    And 서버가 500 에러를 반환한다
    Then "삭제에 실패했습니다." Toast 에러 알림이 표시된다
    And 모달이 유지된다
    And "삭제" 버튼이 원래 상태로 복원된다
    And 카드가 그대로 유지된다
```

---

### 1.4 백엔드 API 응답 분기

#### TC-009: Accept 헤더 기반 JSON 응답

```gherkin
Feature: API 응답 형식 분기
  클라이언트의 Accept 헤더에 따라 적절한 응답 형식을 반환한다

  Scenario: JSON 응답 요청
    Given 활성 구독이 존재한다
    When POST 요청이 "/cancel/{id}"로 전송된다
    And 요청 헤더에 "Accept: application/json"이 포함된다
    Then 응답 Content-Type이 "application/json"이다
    And 응답 본문에 {"success": true, "message": "...", "subscription_id": ..., "is_active": false}가 포함된다
    And 응답 상태 코드가 200이다
```

#### TC-010: 하위 호환성 (Redirect 응답)

```gherkin
  Scenario: HTML 응답 요청 (하위 호환성)
    Given 활성 구독이 존재한다
    When POST 요청이 "/cancel/{id}"로 전송된다
    And 요청 헤더에 "Accept: text/html"이 포함되거나 Accept 헤더가 없다
    Then 응답이 RedirectResponse이다
    And 응답 상태 코드가 303이다
    And Location 헤더가 "/"이다
```

#### TC-011: 존재하지 않는 구독 처리

```gherkin
  Scenario: 존재하지 않는 구독 ID로 요청
    Given 구독 ID 99999가 존재하지 않는다
    When POST 요청이 "/cancel/99999"로 전송된다
    And 요청 헤더에 "Accept: application/json"이 포함된다
    Then 응답 상태 코드가 404이다
    And 응답 본문에 에러 메시지가 포함된다
```

---

### 1.5 사용자 경험 (UX)

#### TC-012: 연속 작업 시 스크롤 유지

```gherkin
Feature: 스크롤 위치 유지
  AJAX 작업 후 스크롤 위치가 유지된다

  Scenario: 여러 구독 연속 비활성화 시 스크롤 유지
    Given 10개의 구독이 존재한다
    And 사용자가 페이지 하단으로 스크롤했다
    And 현재 스크롤 위치가 Y=500px이다
    When 사용자가 8번째 구독의 "비활성화" 버튼을 클릭한다
    And 작업이 완료된다
    Then 스크롤 위치가 Y=500px 근처로 유지된다
    When 사용자가 9번째 구독의 "비활성화" 버튼을 클릭한다
    And 작업이 완료된다
    Then 스크롤 위치가 여전히 유지된다
```

#### TC-013: 빠른 연속 클릭 방지

```gherkin
  Scenario: 로딩 중 중복 클릭 방지
    Given 구독이 존재한다
    When 사용자가 "비활성화" 버튼을 클릭한다
    And 버튼이 로딩 상태로 변경된다
    And 사용자가 같은 버튼을 다시 클릭한다
    Then 추가 요청이 전송되지 않는다
    And 기존 요청이 완료될 때까지 대기한다
```

---

## 2. 엣지 케이스 (Edge Cases)

### 2.1 동시성 문제

#### EC-001: 동일 구독 동시 수정

```gherkin
  Scenario: 두 탭에서 동일 구독 동시 비활성화 시도
    Given 사용자가 두 개의 브라우저 탭에서 같은 페이지를 열었다
    And 두 탭 모두 구독 "AI 논문"이 활성 상태로 표시된다
    When 탭1에서 "비활성화" 버튼을 클릭한다
    And 거의 동시에 탭2에서도 "비활성화" 버튼을 클릭한다
    Then 첫 번째 요청이 성공한다
    And 두 번째 요청도 성공한다 (이미 비활성 상태이지만 에러 없음)
    And 두 탭 모두 비활성 상태를 표시한다
```

### 2.2 네트워크 상태

#### EC-002: 느린 네트워크 응답

```gherkin
  Scenario: 3초 이상 응답 지연 시 UX
    Given 네트워크 응답이 3초 이상 지연된다
    When 사용자가 "비활성화" 버튼을 클릭한다
    Then 버튼에 로딩 상태가 계속 표시된다
    And 사용자가 다른 작업을 수행할 수 있다
    And 응답이 도착하면 정상적으로 처리된다
```

#### EC-003: 오프라인 상태

```gherkin
  Scenario: 네트워크 연결 끊김
    Given 사용자의 네트워크 연결이 끊어졌다
    When 사용자가 "삭제" 버튼을 클릭한다
    And 확인 모달에서 "삭제"를 클릭한다
    Then 네트워크 에러가 발생한다
    And "오류가 발생했습니다: Failed to fetch" Toast가 표시된다
    And 카드가 삭제되지 않는다
```

### 2.3 DOM 상태

#### EC-004: 카드가 이미 제거된 경우

```gherkin
  Scenario: 삭제 요청 중 DOM에서 카드가 제거됨
    Given 삭제 요청이 진행 중이다
    And 다른 탭에서 해당 구독이 삭제되었다
    And 현재 탭의 DOM에서 카드가 이미 제거되었다
    When 삭제 요청 응답이 도착한다
    Then 에러 없이 완료된다
    And Toast 알림이 표시된다
    And 구독 개수만 업데이트된다
```

---

## 3. 성공 기준 (Success Criteria)

### 3.1 기능 완료 기준

| 기준 ID | 기준 설명 | 검증 방법 |
|---------|-----------|-----------|
| SC-001 | 3개 버튼 모두 페이지 새로고침 없이 동작 | 수동 테스트 |
| SC-002 | 모든 작업에 Toast 알림 표시 | 수동 테스트 |
| SC-003 | 삭제 시 커스텀 모달 표시 | 수동 테스트 |
| SC-004 | 백엔드 하위 호환성 유지 | API 테스트 |
| SC-005 | 에러 발생 시 적절한 피드백 | 수동 테스트 |

### 3.2 성능 기준

| 기준 ID | 기준 설명 | 목표값 |
|---------|-----------|--------|
| PC-001 | 버튼 클릭 후 로딩 상태 표시 | 100ms 이내 |
| PC-002 | 서버 응답 시간 (정상 조건) | 500ms 이내 |
| PC-003 | 카드 제거 애니메이션 완료 | 450ms |

### 3.3 품질 기준

| 기준 ID | 기준 설명 | 목표 |
|---------|-----------|------|
| QC-001 | JavaScript 에러 없음 | 0개 |
| QC-002 | 콘솔 경고 없음 | 0개 |
| QC-003 | 백엔드 테스트 커버리지 | 85% 이상 |

---

## 4. Definition of Done (DoD)

이 SPEC은 다음 조건이 모두 충족될 때 완료된 것으로 간주합니다:

### 4.1 코드 완료

- [x] routes.py의 3개 엔드포인트에 JSON 응답 분기 구현
- [x] index.html의 3개 Form을 Button으로 전환
- [x] JavaScript 이벤트 핸들러 구현
- [x] 삭제 확인 모달 구현
- [x] 카드 상태 업데이트 함수 구현
- [x] 카드 제거 애니메이션 구현

### 4.2 테스트 완료

- [x] 백엔드 단위 테스트 작성 및 통과 (14개 테스트 통과)
- [ ] TC-001 ~ TC-013 수동 테스트 통과
- [ ] EC-001 ~ EC-004 엣지 케이스 테스트 통과
- [ ] 크로스 브라우저 테스트 (Chrome, Firefox, Safari)

### 4.3 문서화 완료

- [x] 코드 주석 작성
- [ ] API 변경 사항 문서화

### 4.4 검토 완료

- [ ] 코드 리뷰 승인
- [ ] QA 테스트 승인

---

## 5. 검증 방법 (Verification Methods)

### 5.1 자동화 테스트

```python
# tests/test_routes.py

import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_cancel_returns_json_when_accept_json(client: AsyncClient, subscription):
    """Accept: application/json 시 JSON 응답 반환"""
    response = await client.post(
        f"/cancel/{subscription.id}",
        headers={"Accept": "application/json"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["is_active"] is False
    assert "message" in data

@pytest.mark.asyncio
async def test_cancel_returns_redirect_when_no_accept_header(client: AsyncClient, subscription):
    """Accept 헤더 없을 시 Redirect 응답 반환 (하위 호환성)"""
    response = await client.post(
        f"/cancel/{subscription.id}",
        follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/"

@pytest.mark.asyncio
async def test_cancel_nonexistent_returns_404(client: AsyncClient):
    """존재하지 않는 구독 ID 시 404 반환"""
    response = await client.post(
        "/cancel/99999",
        headers={"Accept": "application/json"}
    )
    assert response.status_code == 404
```

### 5.2 수동 테스트 체크리스트

```markdown
## 수동 테스트 체크리스트

### 비활성화 버튼
- [ ] 클릭 시 페이지 새로고침 없음
- [ ] 로딩 상태 표시됨
- [ ] 성공 Toast 표시됨
- [ ] 배지가 "비활성"으로 변경됨
- [ ] 카드에 opacity 적용됨
- [ ] 버튼이 "활성화"로 변경됨

### 활성화 버튼
- [ ] 클릭 시 페이지 새로고침 없음
- [ ] 로딩 상태 표시됨
- [ ] 성공 Toast 표시됨
- [ ] 배지가 "활성"으로 변경됨 (pulse 애니메이션)
- [ ] 카드에서 opacity 제거됨
- [ ] 버튼이 "비활성화"로 변경됨

### 삭제 버튼
- [ ] 클릭 시 확인 모달 표시됨
- [ ] 모달에 구독 이름 표시됨
- [ ] "취소" 클릭 시 모달 닫힘
- [ ] 배경 클릭 시 모달 닫힘
- [ ] "삭제" 클릭 시 로딩 상태 표시됨
- [ ] 성공 시 카드 애니메이션과 함께 제거됨
- [ ] 구독 개수 배지 업데이트됨
- [ ] 성공 Toast 표시됨

### 공통
- [ ] 스크롤 위치 유지됨
- [ ] 연속 클릭 시 중복 요청 방지됨
- [ ] 에러 시 적절한 Toast 표시됨
```

---

## 6. 테스트 데이터 (Test Data)

### 6.1 테스트용 구독 데이터

```json
{
  "subscriptions": [
    {
      "id": 1,
      "name": "AI 논문 알림",
      "email": "test@example.com",
      "is_active": true
    },
    {
      "id": 2,
      "name": "의료 영상 연구",
      "email": "test@example.com",
      "is_active": false
    },
    {
      "id": 3,
      "name": "딥러닝 논문",
      "email": "test@example.com",
      "is_active": true
    }
  ]
}
```

### 6.2 예상 API 응답

**성공 응답 (비활성화)**:
```json
{
  "success": true,
  "message": "구독이 비활성화되었습니다",
  "subscription_id": 1,
  "is_active": false
}
```

**성공 응답 (활성화)**:
```json
{
  "success": true,
  "message": "구독이 활성화되었습니다",
  "subscription_id": 2,
  "is_active": true
}
```

**성공 응답 (삭제)**:
```json
{
  "success": true,
  "message": "구독이 삭제되었습니다",
  "subscription_id": 3
}
```

**에러 응답 (404)**:
```json
{
  "detail": "구독을 찾을 수 없습니다"
}
```
