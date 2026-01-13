# SPEC-BUTTON-FORM-001: Form 버튼 AJAX 전환

---
spec_id: SPEC-BUTTON-FORM-001
title: Form 버튼 AJAX 전환
status: Completed
priority: HIGH
author: walehn
created: 2025-01-13
lifecycle: spec-anchored
tags: [frontend, ajax, ux, refactoring]
related_specs: []
---

## HISTORY

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0.0 | 2025-01-13 | walehn | 초기 SPEC 작성 |
| 1.1.0 | 2026-01-13 | walehn | 구현 완료 - 모든 요구사항 충족, 14개 테스트 통과 |

---

## 1. 개요 (Overview)

### 1.1 문제 정의

현재 PubmedSubs 앱의 구독 관리 버튼(비활성화/활성화/삭제)은 전통적인 HTML Form 제출 방식을 사용하고 있어 다음과 같은 UX 문제가 발생합니다:

1. **페이지 전체 리로드**: 버튼 클릭 시 전체 페이지가 새로고침됨
2. **사용자 피드백 부재**: Toast 알림이나 로딩 상태 표시 없음
3. **스크롤 위치 손실**: 리다이렉트 후 페이지 상단으로 이동
4. **일관성 부족**: "즉시 실행" 버튼은 이미 AJAX 기반으로 동작하여 UX 불일치

### 1.2 해결 방안

3개의 Form 기반 버튼을 AJAX 방식으로 전환하여 SPA(Single Page Application)와 유사한 부드러운 사용자 경험을 제공합니다.

### 1.3 범위 (Scope)

**대상 버튼 (3개)**

| 버튼 | 현재 위치 | 현재 동작 | 목표 동작 |
|------|-----------|-----------|-----------|
| 비활성화 | index.html:207-216 | Form POST → /cancel/{id} → Redirect | AJAX POST → JSON → Toast + 카드 상태 변경 |
| 활성화 | index.html:218-229 | Form POST → /activate/{id} → Redirect | AJAX POST → JSON → Toast + 카드 상태 변경 |
| 삭제 | index.html:232-242 | Form POST + confirm() → /delete/{id} → Redirect | AJAX POST + 커스텀 모달 → JSON → Toast + 카드 제거 애니메이션 |

---

## 2. 환경 (Environment)

### 2.1 기술 스택

- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: Jinja2 Templates + Vanilla JavaScript
- **스타일링**: TailwindCSS
- **기존 패턴**: Toast 알림 시스템 (base.html), setLoading 헬퍼 함수

### 2.2 관련 파일

| 파일 | 경로 | 역할 |
|------|------|------|
| routes.py | src/pubmed_subs/api/routes.py | API 엔드포인트 |
| index.html | src/pubmed_subs/templates/index.html | 메인 페이지 템플릿 |
| base.html | src/pubmed_subs/templates/base.html | 기본 레이아웃 (Toast 포함) |

### 2.3 기존 AJAX 패턴 참조

"즉시 실행" 버튼 (index.html:381-405)이 이미 AJAX 패턴을 사용하고 있으며, 이를 참조하여 일관된 구현을 합니다.

---

## 3. 가정 (Assumptions)

### 3.1 기술적 가정

- **ASM-001**: Toast 알림 시스템 (`showToast` 함수)이 base.html에 정의되어 있음
- **ASM-002**: 로딩 상태 헬퍼 (`setLoading` 함수)가 base.html에 정의되어 있음
- **ASM-003**: 기존 "즉시 실행" 버튼의 AJAX 패턴이 안정적으로 동작함
- **ASM-004**: 백엔드에서 Accept 헤더를 기반으로 응답 형식을 분기할 수 있음

### 3.2 비즈니스 가정

- **ASM-005**: 기존 Form 방식의 Fallback은 필요하지 않음 (JavaScript 필수)
- **ASM-006**: 삭제 확인은 브라우저 기본 confirm() 대신 커스텀 모달로 개선

---

## 4. 요구사항 (Requirements) - EARS 형식

### 4.1 기능 요구사항 (Functional Requirements)

#### FR-001: 비활성화 버튼 AJAX 전환

**WHEN** 사용자가 활성 상태 구독 카드의 "비활성화" 버튼을 클릭하면
**THEN** 시스템은 AJAX POST 요청을 `/cancel/{id}` 엔드포인트로 전송하고,
성공 시 해당 카드의 상태 배지를 "비활성"으로 변경하고 Toast 알림을 표시해야 한다.

#### FR-002: 활성화 버튼 AJAX 전환

**WHEN** 사용자가 비활성 상태 구독 카드의 "활성화" 버튼을 클릭하면
**THEN** 시스템은 AJAX POST 요청을 `/activate/{id}` 엔드포인트로 전송하고,
성공 시 해당 카드의 상태 배지를 "활성"으로 변경하고 Toast 알림을 표시해야 한다.

#### FR-003: 삭제 버튼 AJAX 전환

**WHEN** 사용자가 구독 카드의 "삭제" 버튼을 클릭하면
**THEN** 시스템은 커스텀 확인 모달을 표시해야 한다.

**WHEN** 사용자가 확인 모달에서 "삭제" 버튼을 클릭하면
**THEN** 시스템은 AJAX POST 요청을 `/delete/{id}` 엔드포인트로 전송하고,
성공 시 해당 카드를 애니메이션과 함께 DOM에서 제거하고 Toast 알림을 표시해야 한다.

#### FR-004: 백엔드 JSON 응답 지원

**WHEN** 클라이언트가 Accept 헤더에 `application/json`을 포함하여 요청하면
**THEN** `/cancel/{id}`, `/activate/{id}`, `/delete/{id}` 엔드포인트는 JSON 형식으로 응답해야 한다.

**IF** Accept 헤더가 `text/html`이거나 없는 경우
**THEN** 기존처럼 RedirectResponse를 반환해야 한다 (하위 호환성).

### 4.2 비기능 요구사항 (Non-Functional Requirements)

#### NFR-001: 응답 시간

시스템은 **항상** 버튼 클릭 후 500ms 이내에 로딩 상태를 표시해야 한다.

#### NFR-002: 사용자 피드백

시스템은 **항상** 작업 완료/실패 시 Toast 알림으로 결과를 사용자에게 알려야 한다.

#### NFR-003: 시각적 연속성

시스템은 **항상** 작업 완료 후 스크롤 위치를 유지해야 한다.

#### NFR-004: 애니메이션

**WHEN** 구독이 삭제되면
**THEN** 카드는 fade-out 및 slide-up 애니메이션과 함께 DOM에서 제거되어야 한다.

### 4.3 제약 사항 (Constraints)

#### CON-001: 기존 코드 호환성

시스템은 기존 Form 방식을 완전히 제거하되, 백엔드 API는 하위 호환성을 유지해야 한다.

#### CON-002: 외부 라이브러리 제한

시스템은 추가 JavaScript 라이브러리 없이 Vanilla JavaScript로 구현해야 한다.

---

## 5. 명세 (Specifications)

### 5.1 백엔드 API 명세

#### 5.1.1 /cancel/{subscription_id} 엔드포인트 수정

**현재 응답**:
```python
return RedirectResponse(url="/", status_code=303)
```

**변경 후 응답** (Accept 헤더 기반 분기):
```python
# Accept: application/json인 경우
return {
    "success": True,
    "message": "구독이 비활성화되었습니다",
    "subscription_id": subscription_id,
    "is_active": False
}

# 그 외의 경우 (하위 호환성)
return RedirectResponse(url="/", status_code=303)
```

#### 5.1.2 /activate/{subscription_id} 엔드포인트 수정

**변경 후 JSON 응답**:
```python
return {
    "success": True,
    "message": "구독이 활성화되었습니다",
    "subscription_id": subscription_id,
    "is_active": True
}
```

#### 5.1.3 /delete/{subscription_id} 엔드포인트 수정

**변경 후 JSON 응답**:
```python
return {
    "success": True,
    "message": "구독이 삭제되었습니다",
    "subscription_id": subscription_id
}
```

### 5.2 프론트엔드 명세

#### 5.2.1 버튼 HTML 구조 변경

**현재 (Form 기반)**:
```html
<form action="/cancel/{{ sub.id }}" method="post" class="inline">
    <button type="submit" class="...">비활성화</button>
</form>
```

**변경 후 (data-* 속성 기반)**:
```html
<button type="button"
        class="cancel-subscription ..."
        data-id="{{ sub.id }}"
        data-name="{{ sub.name }}">
    비활성화
</button>
```

#### 5.2.2 JavaScript 이벤트 핸들러

```javascript
// 비활성화 버튼
document.querySelectorAll('.cancel-subscription').forEach(btn => {
    btn.addEventListener('click', async function() {
        const id = this.dataset.id;
        // AJAX 처리 및 DOM 업데이트
    });
});

// 활성화 버튼
document.querySelectorAll('.activate-subscription').forEach(btn => {
    btn.addEventListener('click', async function() {
        const id = this.dataset.id;
        // AJAX 처리 및 DOM 업데이트
    });
});

// 삭제 버튼 (모달 확인 포함)
document.querySelectorAll('.delete-subscription').forEach(btn => {
    btn.addEventListener('click', function() {
        const id = this.dataset.id;
        const name = this.dataset.name;
        showDeleteConfirmModal(id, name);
    });
});
```

#### 5.2.3 삭제 확인 모달

기존 `result-modal`과 유사한 구조의 확인 모달을 추가합니다:

```html
<div id="delete-confirm-modal" class="fixed inset-0 z-50 hidden ...">
    <div class="glass max-w-md w-full rounded-3xl ...">
        <div class="p-6 text-center">
            <h3 class="text-lg font-bold">구독 삭제 확인</h3>
            <p id="delete-confirm-message" class="text-slate-600 ..."></p>
            <div class="flex gap-3 mt-6">
                <button id="cancel-delete-btn" class="...">취소</button>
                <button id="confirm-delete-btn" class="...">삭제</button>
            </div>
        </div>
    </div>
</div>
```

#### 5.2.4 카드 상태 업데이트 함수

```javascript
function updateCardStatus(subscriptionId, isActive) {
    const card = document.querySelector(`[data-subscription-id="${subscriptionId}"]`);
    const badge = card.querySelector('.status-badge');
    const cancelBtn = card.querySelector('.cancel-subscription');
    const activateBtn = card.querySelector('.activate-subscription');

    if (isActive) {
        badge.innerHTML = '활성 배지 HTML';
        card.classList.remove('opacity-60');
        // 버튼 전환
    } else {
        badge.innerHTML = '비활성 배지 HTML';
        card.classList.add('opacity-60');
        // 버튼 전환
    }
}
```

#### 5.2.5 카드 제거 애니메이션

```javascript
function removeCardWithAnimation(subscriptionId) {
    const card = document.querySelector(`[data-subscription-id="${subscriptionId}"]`);
    card.classList.add('animate-fade-out');
    card.addEventListener('animationend', () => {
        card.remove();
        updateSubscriptionCount();
    });
}
```

---

## 6. 추적성 (Traceability)

### 6.1 요구사항-파일 매핑

| 요구사항 ID | 관련 파일 | 변경 유형 |
|-------------|-----------|-----------|
| FR-001 | routes.py, index.html | 수정 |
| FR-002 | routes.py, index.html | 수정 |
| FR-003 | routes.py, index.html | 수정 |
| FR-004 | routes.py | 수정 |
| NFR-001 | index.html | 수정 |
| NFR-002 | index.html | 수정 |
| NFR-003 | index.html | 수정 |
| NFR-004 | index.html | 신규 CSS |

### 6.2 테스트 매핑

| 요구사항 ID | 테스트 시나리오 |
|-------------|-----------------|
| FR-001 | TC-001: 비활성화 버튼 클릭 시 AJAX 요청 및 UI 업데이트 |
| FR-002 | TC-002: 활성화 버튼 클릭 시 AJAX 요청 및 UI 업데이트 |
| FR-003 | TC-003: 삭제 버튼 클릭 시 모달 표시 및 삭제 처리 |
| FR-004 | TC-004: Accept 헤더 기반 응답 분기 |

---

## 7. 참고 자료 (References)

- 기존 "즉시 실행" 버튼 AJAX 구현: index.html:381-405
- Toast 알림 시스템: base.html의 `showToast` 함수
- 모달 구현 참조: index.html:266-278 (result-modal)
