# SPEC-BUTTON-AJAX-001: 기존 AJAX 버튼 개선

---
spec_id: SPEC-BUTTON-AJAX-001
title: 기존 AJAX 버튼 개선
status: Completed
priority: HIGH
author: walehn
created: 2026-01-13
completed: 2026-01-13
lifecycle: spec-anchored
tags: [frontend, ajax, ux, loading-state, error-handling]
related_specs: [SPEC-BUTTON-FORM-001]
---

## HISTORY

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0.0 | 2026-01-13 | walehn | 초기 SPEC 작성 |
| 1.1.0 | 2026-01-13 | walehn | TDD 구현 완료 - 29개 테스트 통과 |
| 1.2.0 | 2026-01-13 | walehn | 문서 동기화 및 상태 Completed로 변경 |

---

## 1. 개요 (Overview)

### 1.1 문제 정의

현재 PubmedSubs 앱의 AJAX 버튼들(AI 쿼리 생성, 즉시 실행, 미리보기 검색, 구독하기)은 기본적인 AJAX 기능은 갖추고 있으나, 일관성과 견고성 측면에서 다음과 같은 문제가 있습니다:

**문제점 분석:**

| 버튼 | 로딩 상태 | 오류 처리 | 피드백 | 타임아웃 | 재시도 |
|------|-----------|-----------|--------|----------|--------|
| AI 쿼리 생성 (generate-btn) | O (setLoading) | 일반 메시지 | Toast | X | X |
| 즉시 실행 (폼 내부 run-now-btn) | **X** | **X** | **없음** | X | X |
| 구독하기 (form submit) | O (setLoading) | 일반 메시지 | Toast + 리로드 | X | X |
| 즉시 실행 (목록 run-subscription) | O (setLoading) | 일반 메시지 | Modal | X | X |

**핵심 문제:**

1. **로딩 상태 불일치**: 폼 내부 "즉시 실행" 버튼에 로딩 표시가 전혀 없음
2. **오류 처리 불일치**: 일부는 `error.message` 표시, 일부는 고정 메시지
3. **피드백 불일치**: Toast, Modal, 리로드, 무피드백이 혼재
4. **Ollama AI 호출 타임아웃 미처리**: AI 호출은 수십 초 이상 걸릴 수 있으나 처리 없음
5. **재시도 옵션 부재**: 네트워크 오류 시 사용자가 처음부터 다시 시작해야 함
6. **버튼 비활성화 미관리**: 진행 중 중복 클릭 가능

### 1.2 해결 방안

4개의 AJAX 버튼에 대해 일관된 UX 패턴을 적용하여 사용자 경험을 개선합니다:

1. **통일된 로딩 상태**: 모든 버튼에 setLoading 적용
2. **표준화된 오류 처리**: 오류 유형별 메시지 + 재시도 옵션
3. **일관된 피드백**: Toast 기반 통일 + 필요시 Modal
4. **타임아웃 처리**: Ollama 호출에 대한 타임아웃 및 진행 상황 표시
5. **중복 클릭 방지**: 버튼 비활성화 상태 관리

### 1.3 범위 (Scope)

**대상 버튼 (4개)**

| 버튼 ID | 위치 | 주요 개선 사항 |
|---------|------|----------------|
| generate-btn | index.html:318-365 | 타임아웃 처리, 재시도 옵션, 진행 상태 표시 |
| run-now-btn | index.html:368-378 | 로딩 상태 추가, 오류 처리 추가, Toast 피드백 |
| form submit | index.html:381-405 | 타임아웃 처리, 재시도 옵션 |
| run-subscription | index.html:408-432 | 타임아웃 처리, 재시도 옵션 |

---

## 2. 환경 (Environment)

### 2.1 기술 스택

- **Backend**: FastAPI (Python 3.9+)
- **Frontend**: Jinja2 Templates + Vanilla JavaScript
- **스타일링**: TailwindCSS
- **AI 서비스**: Ollama (로컬, gemma3 모델)
- **기존 패턴**: Toast 알림 시스템 (base.html), setLoading 헬퍼 함수

### 2.2 관련 파일

| 파일 | 경로 | 역할 |
|------|------|------|
| routes.py | src/pubmed_subs/api/routes.py | API 엔드포인트 |
| index.html | src/pubmed_subs/templates/index.html | 메인 페이지 템플릿 |
| base.html | src/pubmed_subs/templates/base.html | 기본 레이아웃 (Toast, setLoading 포함) |

### 2.3 성능 특성

- **Ollama AI 쿼리 생성**: 평균 5-15초, 최대 60초 이상 가능
- **Ollama AI 번역**: 논문당 평균 3-10초
- **PubMed API**: 평균 1-3초
- **로컬 DB 작업**: 100ms 미만

---

## 3. 가정 (Assumptions)

### 3.1 기술적 가정

- **ASM-001**: `showToast(message, type)` 함수가 base.html에 정의되어 있음
  - 지원 타입: 'success', 'error', 'warning', 'info'
- **ASM-002**: `setLoading(button, isLoading, text)` 함수가 base.html에 정의되어 있음
  - 버튼 내용을 스피너 + 텍스트로 교체
- **ASM-003**: Ollama 서비스가 `http://localhost:11434`에서 실행 중
- **ASM-004**: 네트워크 장애는 간헐적이며 재시도로 해결 가능

### 3.2 비즈니스 가정

- **ASM-005**: 사용자는 AI 작업이 시간이 걸린다는 것을 인지하고 있음
- **ASM-006**: 60초 이상 응답이 없으면 서비스 문제로 간주
- **ASM-007**: 재시도는 최대 1회로 제한 (무한 재시도 방지)

---

## 4. 요구사항 (Requirements) - EARS 형식

### 4.1 기능 요구사항 (Functional Requirements)

#### FR-001: 통일된 로딩 상태 관리

**시스템은 항상** 모든 AJAX 버튼 클릭 시 즉시 (100ms 이내) 로딩 상태를 표시해야 한다.

**WHEN** AJAX 버튼이 클릭되면
**THEN** 시스템은 다음을 수행해야 한다:
1. 해당 버튼에 `setLoading(button, true, '작업 텍스트')` 적용
2. 버튼 및 관련 폼 요소 비활성화 (disabled)
3. 작업 완료 또는 실패 시 로딩 상태 해제

#### FR-002: 폼 내부 즉시 실행 버튼 개선

**WHEN** 사용자가 폼 내부의 "즉시 실행" 버튼(run-now-btn)을 클릭하면
**THEN** 시스템은 다음을 수행해야 한다:
1. `setLoading(button, true, '구독 생성 및 실행 중...')` 적용
2. `/subscribe` POST 요청 후 응답의 subscription_id로 `/run-now/{id}` POST 요청
3. 성공 시 Toast 알림 표시 후 페이지 리로드
4. 실패 시 오류 Toast 표시 및 로딩 해제

#### FR-003: AI 쿼리 생성 타임아웃 처리

**WHEN** AI 쿼리 생성(generate-btn) 요청이 30초를 초과하면
**THEN** 시스템은 다음을 수행해야 한다:
1. 로딩 텍스트를 'AI 분석이 예상보다 오래 걸리고 있습니다...'로 변경
2. 60초 초과 시 타임아웃 오류 표시 및 재시도 옵션 제공

#### FR-004: 표준화된 오류 처리

**WHEN** AJAX 요청이 실패하면
**THEN** 시스템은 오류 유형에 따라 다음 메시지를 표시해야 한다:

| 오류 유형 | 메시지 | 재시도 옵션 |
|-----------|--------|-------------|
| 네트워크 오류 | "네트워크 연결을 확인해주세요" | O |
| 타임아웃 | "서버 응답 시간이 초과되었습니다" | O |
| 서버 오류 (5xx) | "서버에 문제가 발생했습니다. 잠시 후 다시 시도해주세요" | O |
| 클라이언트 오류 (4xx) | 서버에서 반환한 에러 메시지 | X |
| Ollama 연결 실패 | "AI 서비스(Ollama)에 연결할 수 없습니다" | O |

#### FR-005: 재시도 옵션 제공

**WHEN** 재시도 가능한 오류가 발생하면
**THEN** 시스템은 Toast에 "다시 시도" 버튼을 포함하거나,
오류 메시지와 함께 자동 재시도 카운트다운(3초)을 표시해야 한다.

#### FR-006: 진행 상태 피드백

**WHEN** AI 쿼리 생성 작업이 진행 중이면
**THEN** 시스템은 경과 시간에 따라 로딩 텍스트를 업데이트해야 한다:
- 0-5초: "AI 분석 중..."
- 5-15초: "쿼리를 생성하고 있습니다..."
- 15-30초: "AI 분석이 예상보다 오래 걸리고 있습니다..."
- 30초+: "거의 완료되었습니다. 조금만 기다려주세요..."

### 4.2 비기능 요구사항 (Non-Functional Requirements)

#### NFR-001: 응답성

**시스템은 항상** 버튼 클릭 후 100ms 이내에 시각적 피드백(로딩 상태)을 제공해야 한다.

#### NFR-002: 일관성

**시스템은 항상** 모든 AJAX 버튼에 동일한 패턴의 로딩/성공/오류 처리를 적용해야 한다.

#### NFR-003: 접근성

**시스템은 항상** 로딩 상태에서 버튼의 aria-busy="true" 속성을 설정해야 한다.

#### NFR-004: 중복 방지

**시스템은 항상** AJAX 요청 진행 중에는 해당 버튼의 중복 클릭을 방지해야 한다.

### 4.3 제약 사항 (Constraints)

#### CON-001: Vanilla JavaScript

시스템은 추가 JavaScript 라이브러리 없이 Vanilla JavaScript로 구현해야 한다.

#### CON-002: 기존 함수 활용

시스템은 기존 `showToast`, `setLoading` 함수를 최대한 활용해야 한다.

#### CON-003: 하위 호환성

시스템은 기존 성공 시나리오의 동작을 변경하지 않아야 한다.

---

## 5. 명세 (Specifications)

### 5.1 공통 유틸리티 함수

#### 5.1.1 AJAX 래퍼 함수

```javascript
/**
 * 표준화된 AJAX 요청 함수
 * @param {Object} options - 요청 옵션
 * @param {string} options.url - 요청 URL
 * @param {string} options.method - HTTP 메서드 (기본: 'POST')
 * @param {FormData|Object} options.body - 요청 본문
 * @param {number} options.timeout - 타임아웃 (ms, 기본: 60000)
 * @param {Function} options.onProgress - 진행 콜백 (경과 시간)
 * @returns {Promise<Object>} - 응답 데이터
 */
async function ajaxRequest(options) {
    const { url, method = 'POST', body, timeout = 60000, onProgress } = options;

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);

    // 진행 상태 업데이트 인터벌
    let progressInterval;
    if (onProgress) {
        const startTime = Date.now();
        progressInterval = setInterval(() => {
            onProgress(Date.now() - startTime);
        }, 1000);
    }

    try {
        const response = await fetch(url, {
            method,
            body,
            signal: controller.signal
        });

        clearTimeout(timeoutId);
        if (progressInterval) clearInterval(progressInterval);

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new AjaxError(response.status, errorData.message || getStatusMessage(response.status));
        }

        return await response.json();
    } catch (error) {
        clearTimeout(timeoutId);
        if (progressInterval) clearInterval(progressInterval);

        if (error.name === 'AbortError') {
            throw new AjaxError(0, '서버 응답 시간이 초과되었습니다', true);
        }
        if (error instanceof AjaxError) {
            throw error;
        }
        throw new AjaxError(0, '네트워크 연결을 확인해주세요', true);
    }
}
```

#### 5.1.2 커스텀 에러 클래스

```javascript
class AjaxError extends Error {
    constructor(status, message, retryable = false) {
        super(message);
        this.status = status;
        this.retryable = retryable;
    }
}
```

#### 5.1.3 오류 상태 코드 메시지 매핑

```javascript
function getStatusMessage(status) {
    const messages = {
        400: '잘못된 요청입니다',
        401: '인증이 필요합니다',
        403: '접근 권한이 없습니다',
        404: '요청한 리소스를 찾을 수 없습니다',
        500: '서버에 문제가 발생했습니다',
        502: 'AI 서비스(Ollama)에 연결할 수 없습니다',
        503: '서비스가 일시적으로 사용 불가능합니다'
    };
    return messages[status] || '오류가 발생했습니다';
}
```

### 5.2 버튼별 개선 명세

#### 5.2.1 AI 쿼리 생성 버튼 (generate-btn)

**현재 코드 위치**: index.html:318-365

**개선 사항**:
- 진행 상태 텍스트 업데이트
- 타임아웃 처리 (60초)
- 재시도 옵션

#### 5.2.2 폼 내부 즉시 실행 버튼 (run-now-btn)

**현재 코드 위치**: index.html:368-378

**현재 코드**:
```javascript
document.getElementById('run-now-btn').addEventListener('click', async function() {
    const formData = new FormData(subscriptionForm);
    const response = await fetch('/subscribe', {
        method: 'POST',
        body: formData
    });

    if (response.ok) {
        window.location.reload();
    }
});
```

**개선된 코드**:
```javascript
document.getElementById('run-now-btn').addEventListener('click', async function() {
    const runNowBtn = this;
    const formData = new FormData(subscriptionForm);

    setLoading(runNowBtn, true, '구독 생성 중...');
    // 다른 폼 버튼들도 비활성화
    generateBtn.disabled = true;
    submitBtn.disabled = true;

    try {
        // 1단계: 구독 생성
        const subscribeResponse = await ajaxRequest({
            url: '/subscribe',
            body: formData,
            timeout: 30000
        });

        if (!subscribeResponse.success) {
            throw new AjaxError(400, subscribeResponse.message || '구독 생성에 실패했습니다');
        }

        // 2단계: 즉시 실행
        setLoading(runNowBtn, true, '논문 검색 및 번역 중...');

        const runResponse = await ajaxRequest({
            url: `/run-now/${subscribeResponse.subscription_id}`,
            timeout: 120000,  // AI 번역 포함으로 타임아웃 연장
            onProgress: (elapsed) => {
                if (elapsed > 30000) {
                    setLoading(runNowBtn, true, 'AI 번역 중... 잠시만 기다려주세요');
                }
            }
        });

        if (runResponse.success) {
            showToast(runResponse.message || '구독이 생성되고 즉시 실행되었습니다!', 'success');
            setTimeout(() => window.location.reload(), 1500);
        } else {
            throw new AjaxError(400, runResponse.message || '실행에 실패했습니다');
        }

    } catch (error) {
        showToast(error.message, 'error');
        if (error.retryable) {
            // 재시도 로직은 별도 구현
        }
    } finally {
        setLoading(runNowBtn, false);
        generateBtn.disabled = false;
        submitBtn.disabled = false;
    }
});
```

### 5.3 Toast 확장 (재시도 버튼 포함)

```javascript
/**
 * 재시도 버튼이 포함된 Toast 표시
 * @param {string} message - 메시지
 * @param {Function} retryCallback - 재시도 콜백
 */
function showRetryableToast(message, retryCallback) {
    // Toast에 "다시 시도" 버튼 추가
    const toast = createToast(message, 'error');
    const retryBtn = document.createElement('button');
    retryBtn.textContent = '다시 시도';
    retryBtn.className = 'ml-3 px-3 py-1 bg-white/20 hover:bg-white/30 rounded-lg text-sm font-medium transition-colors';
    retryBtn.onclick = () => {
        toast.remove();
        retryCallback();
    };
    toast.querySelector('.toast-content').appendChild(retryBtn);
}
```

---

## 6. 추적성 (Traceability)

### 6.1 요구사항-파일 매핑

| 요구사항 ID | 관련 파일 | 변경 유형 |
|-------------|-----------|-----------|
| FR-001 | index.html, base.html | 수정 |
| FR-002 | index.html | 수정 |
| FR-003 | index.html | 수정 |
| FR-004 | index.html, base.html | 신규 함수 |
| FR-005 | base.html | 신규 함수 |
| FR-006 | index.html | 수정 |
| NFR-001 | index.html | 수정 |
| NFR-002 | index.html | 수정 |
| NFR-003 | index.html | 수정 |
| NFR-004 | index.html | 수정 |

### 6.2 테스트 매핑

| 요구사항 ID | 테스트 시나리오 |
|-------------|-----------------|
| FR-001 | TC-001: 모든 버튼 로딩 상태 표시 확인 |
| FR-002 | TC-002: 폼 내부 즉시 실행 버튼 전체 플로우 |
| FR-003 | TC-003: AI 쿼리 생성 타임아웃 처리 |
| FR-004 | TC-004: 오류 유형별 메시지 표시 |
| FR-005 | TC-005: 재시도 버튼 동작 확인 |
| FR-006 | TC-006: 진행 상태 텍스트 업데이트 |

### 6.3 SPEC 간 관계

- **관련 SPEC**: SPEC-BUTTON-FORM-001 (Form 버튼 AJAX 전환)
  - 해당 SPEC에서 구현된 버튼들은 이미 기본 AJAX 패턴 적용됨
  - 본 SPEC은 기존 AJAX 버튼들의 품질 개선에 집중

---

## 7. 참고 자료 (References)

- 기존 setLoading 구현: base.html
- 기존 showToast 구현: base.html
- Ollama API 문서: https://ollama.ai/docs/api
- NCBI Entrez API: https://www.ncbi.nlm.nih.gov/books/NBK25500/
