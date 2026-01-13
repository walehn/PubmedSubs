# SPEC-QUERY-WORKFLOW-001: 구현 계획

---
spec_id: SPEC-QUERY-WORKFLOW-001
document_type: plan
status: Planned
created: 2026-01-13
---

## 1. 구현 전략 개요

### 1.1 접근 방식

**버그 수정 우선 (Bug-First Approach)**

가장 심각한 버그("Unexpected Token" 에러)를 먼저 해결하고, 이후 기능 개선을 순차적으로 진행합니다.

### 1.2 기술적 방향

1. **최소 침습적 수정**: 기존 코드 구조를 최대한 유지
2. **기존 패턴 활용**: SPEC-BUTTON-AJAX-001의 `wants_json_response()` 패턴 활용
3. **점진적 개선**: 각 마일스톤별 검증 후 다음 단계 진행
4. **하위 호환성 보장**: 기존 폼 제출 방식 유지

---

## 2. 마일스톤 (Priority-Based)

### Milestone 1: /subscribe JSON 응답 버그 수정 [CRITICAL]

**목표**: "Unexpected Token" 에러 해결

**현재 상태:**
```python
# routes.py:108
return RedirectResponse(url="/", status_code=303)
# → AJAX 요청 시 HTML 응답을 JSON으로 파싱 시도하여 에러 발생
```

**작업 항목:**

- [ ] `wants_json_response()` 확인 (이미 존재)
- [ ] `/subscribe` 엔드포인트에 JSON 응답 분기 추가
- [ ] 성공 응답: `{"success": true, "subscription_id": <id>}`
- [ ] 에러 응답: `{"success": false, "message": "<에러>"}`
- [ ] 테스트: AJAX로 구독 생성 확인

**파일 변경:**
- `src/pubmed_subs/api/routes.py`: lines 86-110 수정

**검증 기준:**
- [ ] "즉시 실행" 버튼 클릭 시 더 이상 "Unexpected Token" 에러 발생하지 않음
- [ ] 구독이 정상적으로 생성됨
- [ ] 일반 폼 제출 시 기존처럼 리다이렉트 동작

---

### Milestone 2: 쿼리 필드 편집 가능 설정 [HIGH]

**목표**: 사용자가 AI 생성 쿼리를 확인/수정할 수 있게 함

**현재 상태:**
```html
<!-- index.html:77-78 -->
<textarea id="pubmed_query" name="pubmed_query" rows="3" readonly ...>
```

**작업 항목:**

- [ ] `readonly` 속성 제거
- [ ] 배경색을 `bg-gray-50` → `bg-white`로 변경 (편집 가능함을 시각적으로 표시)
- [ ] placeholder 텍스트 추가: "AI가 생성한 쿼리를 확인하고 필요시 수정하세요"
- [ ] 쿼리 편집 시 "변경됨" 표시 추가 (선택)

**파일 변경:**
- `src/pubmed_subs/templates/index.html`: lines 77-78 수정

**검증 기준:**
- [ ] 사용자가 쿼리 필드를 직접 수정할 수 있음
- [ ] 수정된 쿼리가 폼 제출 시 사용됨

---

### Milestone 3: AI 프롬프트 MeSH 표준화 [MEDIUM]

**목표**: AI가 PubMed MeSH term + free-text 표준 쿼리를 생성하도록 개선

**현재 상태:**
- AI가 일반적인 키워드 조합 쿼리 생성
- MeSH 용어 활용 부족
- 날짜 필터 미적용

**작업 항목:**

- [ ] `ollama_service.py`의 프롬프트 템플릿 개선
- [ ] MeSH 용어 우선 사용 지시
- [ ] `[MeSH]` 태그 적용 규칙 추가
- [ ] 날짜 필터 자동 추가 (최근 5년)
- [ ] 응답에 `mesh_terms` 필드 추가 (사용된 MeSH 용어 목록)

**파일 변경:**
- `src/pubmed_subs/services/ollama_service.py`: 프롬프트 수정

**검증 기준:**
- [ ] 생성된 쿼리에 `[MeSH]` 태그 포함
- [ ] 관련 MeSH 용어가 적절히 사용됨
- [ ] 날짜 필터 포함

---

### Milestone 4: 즉시 실행 이메일 발송 통합 [HIGH]

**목표**: "즉시 실행" 후 검색 결과를 이메일로 발송

**현재 상태:**
```python
# routes.py:run_now 엔드포인트
# 이메일 발송 로직 없음
```

**작업 항목:**

- [ ] `email_service.py` 확인 및 필요시 수정
- [ ] `/run-now/{subscription_id}` 엔드포인트에 이메일 발송 추가
- [ ] 이메일 발송 실패 시에도 검색/저장은 성공 처리
- [ ] 응답에 `email_sent`, `email_error` 필드 추가
- [ ] 프론트엔드에 이메일 발송 결과 표시

**파일 변경:**
- `src/pubmed_subs/api/routes.py`: run_now 엔드포인트 수정
- `src/pubmed_subs/templates/index.html`: 결과 표시 UI 수정 (선택)

**검증 기준:**
- [ ] 새 논문 검색 시 이메일 발송됨
- [ ] 이메일 발송 실패해도 논문 저장됨
- [ ] 응답에 이메일 발송 상태 포함

---

### Milestone 5: 쿼리 편집 시 미리보기 갱신 [LOW]

**목표**: 사용자가 쿼리를 수정하면 예상 결과 수를 다시 조회할 수 있게 함

**작업 항목:**

- [ ] 쿼리 필드 변경 감지 이벤트 추가
- [ ] 쿼리 변경 시 "미리보기" 버튼 활성화 또는 자동 갱신
- [ ] 기존 `/preview-search` 엔드포인트 활용

**파일 변경:**
- `src/pubmed_subs/templates/index.html`: JavaScript 이벤트 핸들러 추가

**검증 기준:**
- [ ] 쿼리 수정 후 미리보기 클릭 시 새 결과 수 표시
- [ ] 기존 쿼리와 동일하면 재조회 생략 (선택)

---

## 3. 기술적 접근

### 3.1 /subscribe JSON 응답 패턴

SPEC-BUTTON-AJAX-001에서 이미 `/cancel`, `/delete`, `/activate` 엔드포인트에 적용된 패턴을 동일하게 사용:

```python
@router.post("/subscribe")
async def subscribe(request: Request, ...):
    try:
        # 구독 생성 로직
        subscription = Subscription(...)
        db.add(subscription)
        await db.commit()
        await db.refresh(subscription)

        if wants_json_response(request):
            return {
                "success": True,
                "subscription_id": subscription.id,
                "message": "구독이 생성되었습니다"
            }
        return RedirectResponse(url="/", status_code=303)

    except Exception as e:
        if wants_json_response(request):
            return {"success": False, "message": str(e)}
        raise HTTPException(status_code=500, detail=str(e))
```

### 3.2 프론트엔드 "즉시 실행" 플로우 수정

```javascript
// index.html: run-now-btn 이벤트 핸들러
document.getElementById('run-now-btn').addEventListener('click', async function() {
    const runNowBtn = this;
    const formData = new FormData(subscriptionForm);

    setLoading(runNowBtn, true, '구독 생성 중...');

    try {
        // 1. 구독 생성 (JSON 응답 기대)
        const subscribeResponse = await ajaxRequest('/subscribe', {
            method: 'POST',
            body: formData,
            headers: { 'Accept': 'application/json' }
        });

        if (!subscribeResponse.success) {
            throw new Error(subscribeResponse.message);
        }

        // 2. 즉시 실행
        setLoading(runNowBtn, true, '논문 검색 및 번역 중...');
        const runResponse = await ajaxRequest(`/run-now/${subscribeResponse.subscription_id}`, {
            method: 'POST',
            timeout: 120000
        });

        // 3. 결과 표시
        if (runResponse.success) {
            let message = runResponse.message;
            if (runResponse.email_sent) {
                message += ' (이메일 발송 완료)';
            } else if (runResponse.email_error) {
                message += ` (이메일 발송 실패: ${runResponse.email_error})`;
            }
            showToast(message, 'success');
            setTimeout(() => window.location.reload(), 2000);
        }

    } catch (error) {
        showToast(error.message, 'error');
    } finally {
        setLoading(runNowBtn, false);
    }
});
```

### 3.3 이메일 발송 통합

```python
# routes.py: run_now 엔드포인트 끝 부분

# 이메일 발송
email_sent = False
email_error = None

if new_articles and subscription.email:
    try:
        email_service = EmailService()
        await email_service.send_articles_email(
            to_email=subscription.email,
            subscription_name=subscription.name,
            articles=[
                {
                    "title": a.title,
                    "authors": a.authors,
                    "journal": a.journal,
                    "abstract_ko": a.abstract_ko,
                    "url": a.url
                }
                for a in new_articles
            ]
        )
        email_sent = True
    except Exception as e:
        email_error = str(e)
        # 이메일 실패해도 계속 진행

return {
    "success": True,
    "message": f"새 논문 {len(new_articles)}건 검색됨",
    "email_sent": email_sent,
    "email_error": email_error,
    "articles": [...]
}
```

---

## 4. 위험 요소 및 대응

### 4.1 기술적 위험

| 위험 | 영향도 | 대응 방안 |
|------|--------|-----------|
| Gmail OAuth 토큰 만료 | 중 | 토큰 갱신 로직 확인, 에러 시 명확한 안내 |
| Ollama MeSH 용어 정확도 부족 | 저 | 프롬프트에 예시 추가, 사용자 편집 가능 |
| 기존 폼 제출 회귀 | 고 | 비-AJAX 폼 제출 테스트 필수 |

### 4.2 의존성 위험

| 의존성 | 상태 | 비고 |
|--------|------|------|
| wants_json_response() | 확인됨 | routes.py에 존재 |
| ajaxRequest() | 확인됨 | SPEC-BUTTON-AJAX-001에서 구현 |
| EmailService | 확인 필요 | email_service.py 검토 필요 |

---

## 5. 검증 계획

### 5.1 수동 테스트 시나리오

**마일스톤 1 검증:**
1. 폼 작성 후 "즉시 실행" 클릭 → 에러 없이 구독 생성 확인
2. 브라우저 개발자 도구 Network 탭에서 JSON 응답 확인
3. 일반 "구독하기" 버튼 → 기존처럼 리다이렉트 확인

**마일스톤 2 검증:**
1. AI 쿼리 생성 후 쿼리 필드 클릭 → 편집 가능 확인
2. 쿼리 수정 후 폼 제출 → 수정된 쿼리로 저장 확인

**마일스톤 3 검증:**
1. 다양한 자연어 입력으로 쿼리 생성
2. 생성된 쿼리에 `[MeSH]` 태그 포함 확인
3. PubMed에서 직접 쿼리 테스트

**마일스톤 4 검증:**
1. 새 논문이 있는 구독 즉시 실행
2. 지정된 이메일로 발송 확인
3. 이메일 내용에 논문 정보 포함 확인

### 5.2 에지 케이스 테스트

- 이메일 주소 없는 구독 즉시 실행
- Ollama 서비스 중지 상태에서 쿼리 생성
- 빈 쿼리로 폼 제출 시도
- 네트워크 끊김 상태에서 즉시 실행

---

## 6. 관련 문서

- **spec.md**: 상세 요구사항 및 명세
- **acceptance.md**: Given-When-Then 테스트 시나리오
- **SPEC-BUTTON-FORM-001**: Form AJAX 전환 (선행)
- **SPEC-BUTTON-AJAX-001**: AJAX 버튼 개선 (선행)

---

## 7. 추적성 태그

```
TAG: SPEC-QUERY-WORKFLOW-001
RELATED: SPEC-BUTTON-FORM-001, SPEC-BUTTON-AJAX-001
FILES: routes.py, index.html, ollama_service.py, email_service.py
```
