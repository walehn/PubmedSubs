# SPEC-BUTTON-AJAX-001: 구현 계획

---
spec_id: SPEC-BUTTON-AJAX-001
document_type: plan
status: Planned
created: 2026-01-13
---

## 1. 구현 전략 개요

### 1.1 접근 방식

**점진적 개선 (Incremental Improvement)**

기존 동작하는 코드를 유지하면서 단계별로 개선하는 전략을 채택합니다. 각 마일스톤 완료 후 테스트를 통해 회귀 버그를 방지합니다.

### 1.2 기술적 방향

1. **공통 유틸리티 우선**: 재사용 가능한 함수들을 먼저 구현
2. **가장 문제가 큰 버튼 우선**: run-now-btn (로딩 상태 없음) 먼저 개선
3. **타임아웃 처리 추가**: Ollama AI 호출 버튼들에 적용
4. **재시도 로직 추가**: 네트워크 오류 복구 기능

---

## 2. 마일스톤 (Priority-Based)

### Milestone 1: 공통 유틸리티 함수 구현 [Primary Goal]

**목표**: 모든 버튼에서 재사용할 표준화된 AJAX 및 오류 처리 함수 구현

**작업 항목**:

- [ ] `AjaxError` 커스텀 에러 클래스 구현
- [ ] `ajaxRequest()` 표준 AJAX 래퍼 함수 구현
- [ ] `getStatusMessage()` 상태 코드 메시지 매핑 함수 구현
- [ ] `showRetryableToast()` 재시도 버튼 포함 Toast 함수 구현

**파일 변경**:
- `base.html`: 공통 유틸리티 함수 추가 (script 섹션)

**검증 기준**:
- 유틸리티 함수가 정상적으로 로드됨
- 기존 기능에 영향 없음

---

### Milestone 2: run-now-btn 버튼 개선 [Primary Goal]

**목표**: 폼 내부 "즉시 실행" 버튼에 로딩 상태 및 오류 처리 추가

**현재 상태**:
```javascript
// 로딩 상태 없음, 오류 처리 없음
const response = await fetch('/subscribe', ...);
if (response.ok) {
    window.location.reload();
}
```

**작업 항목**:

- [ ] `setLoading()` 적용 ('구독 생성 및 실행 중...')
- [ ] 관련 버튼들(generateBtn, submitBtn) 비활성화 처리
- [ ] try-catch 오류 처리 추가
- [ ] 성공 시 Toast 표시 후 리로드
- [ ] 실패 시 오류 Toast 및 버튼 복구

**파일 변경**:
- `index.html`: run-now-btn 이벤트 핸들러 수정 (lines 368-378)

**검증 기준**:
- 버튼 클릭 시 로딩 스피너 표시
- 성공 시 Toast + 페이지 리로드
- 실패 시 오류 Toast + 버튼 복구

---

### Milestone 3: generate-btn 타임아웃 및 진행 상태 [Secondary Goal]

**목표**: AI 쿼리 생성 버튼에 타임아웃 처리 및 진행 상태 피드백 추가

**현재 상태**:
```javascript
setLoading(generateBtn, true, 'AI 분석 중...');
// 타임아웃 없음, 진행 상태 업데이트 없음
```

**작업 항목**:

- [ ] `ajaxRequest()` 활용으로 타임아웃 처리 (60초)
- [ ] `onProgress` 콜백으로 진행 상태 텍스트 업데이트
  - 0-5초: "AI 분석 중..."
  - 5-15초: "쿼리를 생성하고 있습니다..."
  - 15-30초: "AI 분석이 예상보다 오래 걸리고 있습니다..."
  - 30초+: "거의 완료되었습니다..."
- [ ] 타임아웃 시 재시도 옵션 제공
- [ ] Ollama 연결 실패 감지 및 특수 메시지

**파일 변경**:
- `index.html`: generate-btn 이벤트 핸들러 수정 (lines 318-365)

**검증 기준**:
- 5초 간격으로 로딩 텍스트 변경
- 60초 초과 시 타임아웃 오류 + 재시도 버튼
- Ollama 연결 실패 시 명확한 안내 메시지

---

### Milestone 4: 구독 폼 제출 개선 [Secondary Goal]

**목표**: 구독하기 버튼의 오류 처리 및 타임아웃 개선

**현재 상태**:
```javascript
setLoading(submitBtn, true, '구독 중...');
// 일반적인 오류 메시지만 표시
```

**작업 항목**:

- [ ] `ajaxRequest()` 활용으로 표준화
- [ ] 타임아웃 처리 추가 (30초)
- [ ] 구체적인 오류 메시지 표시
- [ ] 네트워크 오류 시 재시도 옵션

**파일 변경**:
- `index.html`: form submit 이벤트 핸들러 수정 (lines 381-405)

**검증 기준**:
- 오류 유형에 따른 구체적 메시지
- 네트워크 오류 시 재시도 가능

---

### Milestone 5: run-subscription 버튼 개선 [Final Goal]

**목표**: 목록의 "즉시 실행" 버튼 타임아웃 및 재시도 개선

**현재 상태**:
```javascript
setLoading(this, true, '실행 중...');
// 타임아웃 없음, AI 번역 시간 고려 안 됨
```

**작업 항목**:

- [ ] `ajaxRequest()` 활용으로 표준화
- [ ] 타임아웃 연장 (120초 - AI 번역 포함)
- [ ] 진행 상태 업데이트
  - "검색 중..."
  - "번역 중... (논문 N개)"
- [ ] 실패 시 재시도 옵션

**파일 변경**:
- `index.html`: run-subscription 이벤트 핸들러 수정 (lines 408-432)

**검증 기준**:
- 긴 작업에도 타임아웃 없이 완료
- 진행 상태 실시간 업데이트
- 실패 시 재시도 가능

---

### Milestone 6: 통합 테스트 및 문서화 [Optional Goal]

**목표**: 전체 버튼 동작 검증 및 코드 문서화

**작업 항목**:

- [ ] 모든 버튼 시나리오 수동 테스트
- [ ] 에지 케이스 테스트 (네트워크 끊김, Ollama 중지 등)
- [ ] 코드 주석 추가
- [ ] SPEC 문서 업데이트 (status: Completed)

**검증 기준**:
- 모든 acceptance criteria 통과
- 회귀 버그 없음

---

## 3. 기술적 접근

### 3.1 공통 유틸리티 구현 위치

```html
<!-- base.html의 </body> 직전 -->
<script>
// ===== AJAX 유틸리티 =====

class AjaxError extends Error {
    constructor(status, message, retryable = false) {
        super(message);
        this.name = 'AjaxError';
        this.status = status;
        this.retryable = retryable;
    }
}

async function ajaxRequest(options) {
    // 구현 내용 (spec.md 5.1.1 참조)
}

function getStatusMessage(status) {
    // 구현 내용 (spec.md 5.1.3 참조)
}

function showRetryableToast(message, retryCallback) {
    // 구현 내용 (spec.md 5.3 참조)
}
</script>
```

### 3.2 버튼 개선 패턴

모든 버튼에 적용할 공통 패턴:

```javascript
buttonElement.addEventListener('click', async function() {
    const btn = this;

    // 1. 로딩 상태 시작
    setLoading(btn, true, '작업 중...');
    btn.disabled = true;
    btn.setAttribute('aria-busy', 'true');

    try {
        // 2. AJAX 요청
        const result = await ajaxRequest({
            url: '/endpoint',
            body: formData,
            timeout: 60000,
            onProgress: (elapsed) => {
                // 진행 상태 업데이트
            }
        });

        // 3. 성공 처리
        if (result.success) {
            showToast(result.message, 'success');
            // 추가 작업...
        } else {
            throw new AjaxError(400, result.message);
        }

    } catch (error) {
        // 4. 오류 처리
        if (error.retryable) {
            showRetryableToast(error.message, () => btn.click());
        } else {
            showToast(error.message, 'error');
        }

    } finally {
        // 5. 로딩 상태 종료
        setLoading(btn, false);
        btn.disabled = false;
        btn.removeAttribute('aria-busy');
    }
});
```

### 3.3 진행 상태 업데이트 로직

```javascript
function getProgressMessage(elapsedMs, operationType) {
    const seconds = Math.floor(elapsedMs / 1000);

    if (operationType === 'ai-query') {
        if (seconds < 5) return 'AI 분석 중...';
        if (seconds < 15) return '쿼리를 생성하고 있습니다...';
        if (seconds < 30) return 'AI 분석이 예상보다 오래 걸리고 있습니다...';
        return '거의 완료되었습니다. 조금만 기다려주세요...';
    }

    if (operationType === 'run-subscription') {
        if (seconds < 10) return '논문 검색 중...';
        if (seconds < 30) return 'AI 번역 중...';
        return 'AI 번역 중... 잠시만 기다려주세요';
    }

    return '처리 중...';
}
```

---

## 4. 위험 요소 및 대응

### 4.1 기술적 위험

| 위험 | 영향도 | 대응 방안 |
|------|--------|-----------|
| Ollama 응답 지연이 예상보다 김 | 중 | 타임아웃을 120초로 연장, 사용자에게 진행 상태 표시 |
| 기존 코드 회귀 버그 | 고 | 각 마일스톤별 수동 테스트, 기존 동작 보존 |
| Toast 재시도 버튼 UX 복잡성 | 저 | 단순한 "다시 시도" 텍스트 버튼으로 구현 |

### 4.2 의존성 위험

| 의존성 | 상태 | 비고 |
|--------|------|------|
| setLoading 함수 | 확인됨 | base.html에 존재 |
| showToast 함수 | 확인됨 | base.html에 존재 |
| Ollama 서비스 | 외부 | 연결 실패 시 명확한 안내 필요 |

---

## 5. 검증 계획

### 5.1 수동 테스트 시나리오

각 마일스톤 완료 시 다음 시나리오를 검증:

1. **정상 케이스**: 모든 버튼이 정상 동작
2. **로딩 상태**: 스피너 및 텍스트 표시 확인
3. **성공 피드백**: Toast 메시지 표시 확인
4. **오류 케이스**: 서버 오류 시 적절한 메시지
5. **네트워크 오류**: 재시도 옵션 표시
6. **타임아웃**: 장시간 대기 후 안내 메시지
7. **중복 클릭 방지**: 로딩 중 버튼 비활성화

### 5.2 에지 케이스 테스트

- Ollama 서비스 중지 상태에서 AI 쿼리 생성
- 네트워크 연결 끊김 상태에서 버튼 클릭
- 빠른 연속 클릭 (더블 클릭)
- 폼 필드 비어있는 상태에서 즉시 실행

---

## 6. 관련 문서

- **spec.md**: 상세 요구사항 및 명세
- **acceptance.md**: Given-When-Then 테스트 시나리오
- **SPEC-BUTTON-FORM-001**: 관련 SPEC (Form 버튼 AJAX 전환)

---

## 7. 추적성 태그

```
TAG: SPEC-BUTTON-AJAX-001
RELATED: SPEC-BUTTON-FORM-001
FILES: index.html, base.html
```
