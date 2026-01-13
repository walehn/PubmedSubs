# SPEC-BUTTON-FORM-001: 구현 계획 (Implementation Plan)

---
spec_id: SPEC-BUTTON-FORM-001
document_type: plan
created: 2025-01-13
author: walehn
---

> **구현 완료**: 2026-01-13
>
> 모든 요구사항이 충족되었으며, 14개의 백엔드 테스트가 통과되었습니다.
> - 백엔드: routes.py의 3개 엔드포인트에 JSON 응답 분기 구현 완료
> - 프론트엔드: 3개 Form을 Button으로 전환, JavaScript 이벤트 핸들러, 삭제 확인 모달, 카드 상태 업데이트 및 제거 애니메이션 구현 완료

## 1. 구현 전략 (Implementation Strategy)

### 1.1 접근 방식

기존 "즉시 실행" 버튼의 AJAX 패턴을 참조하여 일관된 구현을 수행합니다. 백엔드와 프론트엔드를 순차적으로 수정하며, 각 단계에서 테스트를 통해 동작을 검증합니다.

### 1.2 구현 순서

```
Backend → Frontend (HTML) → Frontend (JS) → Testing
```

이 순서를 따르는 이유:
1. 백엔드 API가 JSON 응답을 반환해야 프론트엔드 개발 가능
2. HTML 구조 변경 후 JavaScript 이벤트 바인딩
3. 통합 테스트로 전체 플로우 검증

---

## 2. 작업 분해 (Task Decomposition)

### Phase 1: 백엔드 수정 (Backend)

#### Task 1.1: Accept 헤더 기반 응답 분기 유틸리티 함수 생성

**파일**: `src/pubmed_subs/api/routes.py`

**작업 내용**:
- `wants_json(request)` 헬퍼 함수 추가
- Accept 헤더를 파싱하여 JSON 응답 여부 결정

**코드 예시**:
```python
def wants_json(request: Request) -> bool:
    """클라이언트가 JSON 응답을 원하는지 확인"""
    accept = request.headers.get("accept", "")
    return "application/json" in accept
```

#### Task 1.2: /cancel/{subscription_id} 엔드포인트 수정

**파일**: `src/pubmed_subs/api/routes.py`

**작업 내용**:
- Request 파라미터 추가
- 조건부 JSON/Redirect 응답 반환

**변경 전**:
```python
@router.post("/cancel/{subscription_id}")
async def cancel_subscription(
    subscription_id: int,
    db: AsyncSession = Depends(get_db),
):
```

**변경 후**:
```python
@router.post("/cancel/{subscription_id}")
async def cancel_subscription(
    request: Request,
    subscription_id: int,
    db: AsyncSession = Depends(get_db),
):
```

#### Task 1.3: /activate/{subscription_id} 엔드포인트 수정

**파일**: `src/pubmed_subs/api/routes.py`

**작업 내용**: Task 1.2와 동일한 패턴 적용

#### Task 1.4: /delete/{subscription_id} 엔드포인트 수정

**파일**: `src/pubmed_subs/api/routes.py`

**작업 내용**: Task 1.2와 동일한 패턴 적용

---

### Phase 2: 프론트엔드 HTML 수정 (Frontend HTML)

#### Task 2.1: 구독 카드에 data-subscription-id 속성 추가

**파일**: `src/pubmed_subs/templates/index.html`

**작업 내용**:
- 각 구독 카드 div에 `data-subscription-id="{{ sub.id }}"` 추가
- JavaScript에서 카드를 쉽게 찾을 수 있도록 함

**변경 위치**: 141번 라인 근처

**변경 전**:
```html
<div class="group relative p-5 rounded-2xl ...">
```

**변경 후**:
```html
<div class="group relative p-5 rounded-2xl ..." data-subscription-id="{{ sub.id }}">
```

#### Task 2.2: 비활성화 버튼 Form → Button 전환

**파일**: `src/pubmed_subs/templates/index.html`

**작업 내용**:
- Form 태그 제거
- button에 class 및 data-* 속성 추가

**변경 위치**: 207-216번 라인

**변경 전**:
```html
<form action="/cancel/{{ sub.id }}" method="post" class="inline">
    <button type="submit" class="...">
        비활성화
    </button>
</form>
```

**변경 후**:
```html
<button type="button"
        class="cancel-subscription inline-flex items-center gap-1.5 px-3 py-1.5 text-sm font-medium text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-slate-700 hover:bg-slate-200 dark:hover:bg-slate-600 rounded-lg transition-colors"
        data-id="{{ sub.id }}">
    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M10 9v6m4-6v6m7-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
    </svg>
    비활성화
</button>
```

#### Task 2.3: 활성화 버튼 Form → Button 전환

**파일**: `src/pubmed_subs/templates/index.html`

**작업 내용**: Task 2.2와 동일한 패턴 적용

**변경 위치**: 218-229번 라인

#### Task 2.4: 삭제 버튼 Form → Button 전환

**파일**: `src/pubmed_subs/templates/index.html`

**작업 내용**:
- Form 태그 및 onsubmit confirm() 제거
- button에 class 및 data-* 속성 추가 (name 포함)

**변경 위치**: 232-242번 라인

**변경 후**:
```html
<button type="button"
        class="delete-subscription inline-flex items-center gap-1.5 px-3 py-1.5 text-sm font-medium text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/30 hover:bg-red-100 dark:hover:bg-red-900/50 rounded-lg transition-colors"
        data-id="{{ sub.id }}"
        data-name="{{ sub.name }}">
    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
    </svg>
    삭제
</button>
```

#### Task 2.5: 삭제 확인 모달 추가

**파일**: `src/pubmed_subs/templates/index.html`

**작업 내용**:
- result-modal 다음에 delete-confirm-modal 추가

**추가 위치**: 278번 라인 다음

**추가 내용**:
```html
<!-- Delete Confirm Modal -->
<div id="delete-confirm-modal" class="fixed inset-0 z-50 hidden items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
    <div class="glass max-w-md w-full rounded-3xl shadow-2xl overflow-hidden animate-slide-up">
        <div class="p-6 text-center">
            <div class="w-16 h-16 mx-auto mb-4 rounded-full bg-red-100 dark:bg-red-900/50 flex items-center justify-center">
                <svg class="w-8 h-8 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                          d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
                </svg>
            </div>
            <h3 class="text-lg font-bold text-slate-800 dark:text-slate-100 mb-2">구독 삭제 확인</h3>
            <p id="delete-confirm-message" class="text-slate-600 dark:text-slate-400 mb-6"></p>
            <div class="flex gap-3 justify-center">
                <button id="cancel-delete-btn"
                        class="px-6 py-2.5 rounded-xl bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-300 font-medium hover:bg-slate-200 dark:hover:bg-slate-600 transition-colors">
                    취소
                </button>
                <button id="confirm-delete-btn"
                        class="px-6 py-2.5 rounded-xl bg-red-500 hover:bg-red-600 text-white font-medium shadow-lg shadow-red-500/30 transition-all">
                    삭제
                </button>
            </div>
        </div>
    </div>
</div>
```

---

### Phase 3: 프론트엔드 JavaScript 수정 (Frontend JS)

#### Task 3.1: 비활성화 버튼 이벤트 핸들러 추가

**파일**: `src/pubmed_subs/templates/index.html`

**작업 내용**:
- `document.querySelectorAll('.cancel-subscription')` 이벤트 바인딩
- AJAX POST 요청 및 UI 업데이트 로직

**추가 위치**: DOMContentLoaded 이벤트 핸들러 내부

**코드**:
```javascript
// Cancel Subscription Buttons (비활성화)
document.querySelectorAll('.cancel-subscription').forEach(btn => {
    btn.addEventListener('click', async function() {
        const subscriptionId = this.dataset.id;
        setLoading(this, true, '처리 중...');

        try {
            const response = await fetch(`/cancel/${subscriptionId}`, {
                method: 'POST',
                headers: {
                    'Accept': 'application/json'
                }
            });

            const data = await response.json();

            if (data.success) {
                updateCardStatus(subscriptionId, false);
                showToast(data.message, 'success');
            } else {
                showToast('비활성화에 실패했습니다.', 'error');
            }
        } catch (error) {
            showToast('오류가 발생했습니다: ' + error.message, 'error');
        } finally {
            setLoading(this, false);
        }
    });
});
```

#### Task 3.2: 활성화 버튼 이벤트 핸들러 추가

**파일**: `src/pubmed_subs/templates/index.html`

**작업 내용**: Task 3.1과 유사한 패턴

**코드**:
```javascript
// Activate Subscription Buttons (활성화)
document.querySelectorAll('.activate-subscription').forEach(btn => {
    btn.addEventListener('click', async function() {
        const subscriptionId = this.dataset.id;
        setLoading(this, true, '처리 중...');

        try {
            const response = await fetch(`/activate/${subscriptionId}`, {
                method: 'POST',
                headers: {
                    'Accept': 'application/json'
                }
            });

            const data = await response.json();

            if (data.success) {
                updateCardStatus(subscriptionId, true);
                showToast(data.message, 'success');
            } else {
                showToast('활성화에 실패했습니다.', 'error');
            }
        } catch (error) {
            showToast('오류가 발생했습니다: ' + error.message, 'error');
        } finally {
            setLoading(this, false);
        }
    });
});
```

#### Task 3.3: 삭제 버튼 및 모달 이벤트 핸들러 추가

**파일**: `src/pubmed_subs/templates/index.html`

**작업 내용**:
- 삭제 버튼 클릭 시 모달 표시
- 모달 확인/취소 버튼 이벤트 처리
- 삭제 완료 시 카드 제거 애니메이션

**코드**:
```javascript
// Delete Subscription Modal
const deleteModal = document.getElementById('delete-confirm-modal');
const deleteMessage = document.getElementById('delete-confirm-message');
const cancelDeleteBtn = document.getElementById('cancel-delete-btn');
const confirmDeleteBtn = document.getElementById('confirm-delete-btn');
let pendingDeleteId = null;

// Delete Subscription Buttons (삭제)
document.querySelectorAll('.delete-subscription').forEach(btn => {
    btn.addEventListener('click', function() {
        pendingDeleteId = this.dataset.id;
        const name = this.dataset.name;
        deleteMessage.textContent = `"${name}" 구독을 정말 삭제하시겠습니까? 이 작업은 되돌릴 수 없습니다.`;
        deleteModal.classList.remove('hidden');
        deleteModal.classList.add('flex');
    });
});

// Cancel Delete
cancelDeleteBtn.addEventListener('click', () => {
    deleteModal.classList.add('hidden');
    deleteModal.classList.remove('flex');
    pendingDeleteId = null;
});

// Confirm Delete
confirmDeleteBtn.addEventListener('click', async function() {
    if (!pendingDeleteId) return;

    setLoading(this, true, '삭제 중...');

    try {
        const response = await fetch(`/delete/${pendingDeleteId}`, {
            method: 'POST',
            headers: {
                'Accept': 'application/json'
            }
        });

        const data = await response.json();

        if (data.success) {
            deleteModal.classList.add('hidden');
            deleteModal.classList.remove('flex');
            removeCardWithAnimation(pendingDeleteId);
            showToast(data.message, 'success');
        } else {
            showToast('삭제에 실패했습니다.', 'error');
        }
    } catch (error) {
        showToast('오류가 발생했습니다: ' + error.message, 'error');
    } finally {
        setLoading(this, false);
        pendingDeleteId = null;
    }
});

// Close modal on backdrop click
deleteModal.addEventListener('click', (e) => {
    if (e.target === deleteModal) {
        deleteModal.classList.add('hidden');
        deleteModal.classList.remove('flex');
        pendingDeleteId = null;
    }
});
```

#### Task 3.4: updateCardStatus 헬퍼 함수 구현

**작업 내용**:
- 카드의 상태 배지 변경
- 버튼 전환 (활성화 ↔ 비활성화)
- opacity 클래스 토글

**코드**:
```javascript
function updateCardStatus(subscriptionId, isActive) {
    const card = document.querySelector(`[data-subscription-id="${subscriptionId}"]`);
    if (!card) return;

    const badge = card.querySelector('.absolute.top-4.right-4 span');

    // 기존 버튼 찾기
    const cancelBtn = card.querySelector('.cancel-subscription');
    const activateBtn = card.querySelector('.activate-subscription');

    if (isActive) {
        // 활성 상태로 변경
        card.classList.remove('opacity-60');
        badge.innerHTML = `
            <span class="w-1.5 h-1.5 bg-emerald-500 rounded-full animate-pulse"></span>
            활성
        `;
        badge.className = 'inline-flex items-center gap-1.5 px-2.5 py-1 bg-emerald-100 dark:bg-emerald-900/50 text-emerald-700 dark:text-emerald-300 text-xs font-medium rounded-full';

        // 버튼 전환: 활성화 → 비활성화
        if (activateBtn) {
            const newBtn = createCancelButton(subscriptionId);
            activateBtn.replaceWith(newBtn);
            attachCancelHandler(newBtn);
        }
    } else {
        // 비활성 상태로 변경
        card.classList.add('opacity-60');
        badge.innerHTML = `
            <span class="w-1.5 h-1.5 bg-slate-400 rounded-full"></span>
            비활성
        `;
        badge.className = 'inline-flex items-center gap-1.5 px-2.5 py-1 bg-slate-100 dark:bg-slate-700 text-slate-500 dark:text-slate-400 text-xs font-medium rounded-full';

        // 버튼 전환: 비활성화 → 활성화
        if (cancelBtn) {
            const newBtn = createActivateButton(subscriptionId);
            cancelBtn.replaceWith(newBtn);
            attachActivateHandler(newBtn);
        }
    }
}
```

#### Task 3.5: removeCardWithAnimation 헬퍼 함수 구현

**코드**:
```javascript
function removeCardWithAnimation(subscriptionId) {
    const card = document.querySelector(`[data-subscription-id="${subscriptionId}"]`);
    if (!card) return;

    // 애니메이션 적용
    card.style.transition = 'all 0.3s ease-out';
    card.style.opacity = '0';
    card.style.transform = 'translateX(20px)';
    card.style.height = card.offsetHeight + 'px';

    setTimeout(() => {
        card.style.height = '0';
        card.style.marginBottom = '0';
        card.style.padding = '0';
    }, 150);

    setTimeout(() => {
        card.remove();
        updateSubscriptionCount();
    }, 450);
}

function updateSubscriptionCount() {
    const countBadge = document.querySelector('.lg\\:col-span-3 span.px-3.py-1');
    const cards = document.querySelectorAll('[data-subscription-id]');
    if (countBadge) {
        countBadge.textContent = `${cards.length}개`;
    }
}
```

#### Task 3.6: 버튼 생성 및 핸들러 연결 헬퍼 함수

**코드**:
```javascript
function createCancelButton(subscriptionId) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'cancel-subscription inline-flex items-center gap-1.5 px-3 py-1.5 text-sm font-medium text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-slate-700 hover:bg-slate-200 dark:hover:bg-slate-600 rounded-lg transition-colors';
    btn.dataset.id = subscriptionId;
    btn.innerHTML = `
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M10 9v6m4-6v6m7-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        비활성화
    `;
    return btn;
}

function createActivateButton(subscriptionId) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'activate-subscription inline-flex items-center gap-1.5 px-3 py-1.5 text-sm font-medium text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-900/30 hover:bg-emerald-100 dark:hover:bg-emerald-900/50 rounded-lg transition-colors';
    btn.dataset.id = subscriptionId;
    btn.innerHTML = `
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"/>
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        활성화
    `;
    return btn;
}

function attachCancelHandler(btn) {
    btn.addEventListener('click', async function() {
        // Task 3.1의 핸들러 로직 재사용
    });
}

function attachActivateHandler(btn) {
    btn.addEventListener('click', async function() {
        // Task 3.2의 핸들러 로직 재사용
    });
}
```

---

### Phase 4: 테스트 (Testing)

#### Task 4.1: 백엔드 단위 테스트

**파일**: `tests/test_routes.py` (신규 또는 수정)

**테스트 케이스**:
1. `/cancel/{id}` - Accept: application/json → JSON 응답
2. `/cancel/{id}` - Accept: text/html → RedirectResponse
3. `/activate/{id}` - JSON 응답 검증
4. `/delete/{id}` - JSON 응답 검증
5. 존재하지 않는 ID 요청 시 404 응답

#### Task 4.2: 프론트엔드 수동 테스트

**테스트 시나리오**:
1. 비활성화 버튼 클릭 → Toast + 배지 변경 확인
2. 활성화 버튼 클릭 → Toast + 배지 변경 확인
3. 삭제 버튼 클릭 → 모달 표시 확인
4. 모달 취소 버튼 → 모달 닫힘 확인
5. 모달 삭제 확인 → 카드 제거 애니메이션 확인
6. 연속 작업 시 스크롤 위치 유지 확인

---

## 3. 파일 수정 목록 (File Modification List)

| 파일 경로 | 변경 유형 | 변경 내용 요약 |
|-----------|-----------|----------------|
| src/pubmed_subs/api/routes.py | 수정 | 3개 엔드포인트에 JSON 응답 분기 추가 |
| src/pubmed_subs/templates/index.html | 수정 | Form→Button 전환, 모달 추가, JS 핸들러 추가 |
| tests/test_routes.py | 신규/수정 | 백엔드 테스트 케이스 추가 |

---

## 4. 의존성 및 리스크 (Dependencies & Risks)

### 4.1 의존성

| 의존성 | 설명 | 상태 |
|--------|------|------|
| Toast 시스템 | `showToast` 함수가 base.html에 정의되어야 함 | 확인 필요 |
| setLoading 함수 | 로딩 상태 헬퍼 함수가 존재해야 함 | 확인 필요 |
| TailwindCSS | 애니메이션 및 스타일링에 필요 | 사용 중 |

### 4.2 리스크

| 리스크 | 영향도 | 발생 확률 | 대응 방안 |
|--------|--------|-----------|-----------|
| Toast/setLoading 함수 미존재 | 높음 | 낮음 | base.html 확인 후 필요시 구현 |
| 버튼 전환 시 이벤트 핸들러 유실 | 중간 | 중간 | 동적으로 핸들러 재연결 |
| 동시 클릭 시 중복 요청 | 낮음 | 낮음 | 버튼 비활성화로 방지 |

---

## 5. 마일스톤 (Milestones)

### Primary Goal (최우선)
- 백엔드 3개 엔드포인트 JSON 응답 지원
- 프론트엔드 3개 버튼 AJAX 전환

### Secondary Goal (중요)
- 삭제 확인 커스텀 모달 구현
- 카드 제거 애니메이션 구현

### Final Goal (마무리)
- 테스트 코드 작성
- 코드 리뷰 및 리팩토링

---

## 6. 기술적 결정 사항 (Technical Decisions)

### 6.1 Accept 헤더 기반 분기 선택 이유

- **대안 1**: 별도 API 엔드포인트 생성 (e.g., `/api/cancel/{id}`)
- **대안 2**: Query Parameter 사용 (e.g., `?format=json`)
- **선택**: Accept 헤더 기반 분기

**선택 이유**:
1. RESTful 원칙 준수 (Content Negotiation)
2. URL 구조 변경 불필요
3. 하위 호환성 자동 유지

### 6.2 커스텀 모달 vs 브라우저 confirm()

**선택**: 커스텀 모달

**선택 이유**:
1. UI 일관성 (앱 디자인 시스템 적용)
2. 사용자 경험 향상 (더 많은 정보 제공 가능)
3. 브라우저별 confirm() 스타일 차이 해소
