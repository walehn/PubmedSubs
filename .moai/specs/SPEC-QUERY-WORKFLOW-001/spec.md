# SPEC-QUERY-WORKFLOW-001: AI 쿼리 생성 및 즉시 실행 워크플로우 개선

---
spec_id: SPEC-QUERY-WORKFLOW-001
title: AI 쿼리 생성 및 즉시 실행 워크플로우 개선
status: Completed
priority: CRITICAL
author: walehn
created: 2026-01-13
completed: 2026-01-13
lifecycle: spec-anchored
tags: [frontend, ajax, pubmed-query, mesh-terms, email, workflow]
related_specs: [SPEC-BUTTON-FORM-001, SPEC-BUTTON-AJAX-001]
---

## HISTORY

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0.0 | 2026-01-13 | walehn | 초기 SPEC 작성 |
| 1.1.0 | 2026-01-13 | walehn | 마일스톤 1-4 구현 완료 (버그 수정, UI 개선, 프롬프트 개선, 이메일 통합) |

---

## 1. 개요 (Overview)

### 1.1 문제 정의

현재 PubmedSubs 앱의 AI 쿼리 생성 및 즉시 실행 워크플로우에 다음과 같은 심각한 문제가 있습니다:

**핵심 버그:**

| 문제 | 심각도 | 영향 |
|------|--------|------|
| "즉시 실행" 클릭 시 "Unexpected Token" 에러 | CRITICAL | 기능 완전 불가 |
| PubMed 쿼리 필드가 readonly | HIGH | 사용자 편집 불가 |
| 이메일 발송 기능 미연결 | HIGH | 핵심 기능 누락 |
| AI 쿼리 포맷이 MeSH 표준 미준수 | MEDIUM | 검색 정확도 저하 |

**버그 원인 분석:**

1. **Unexpected Token 에러**: `/subscribe` 엔드포인트가 `RedirectResponse(url="/", status_code=303)` 반환
   - 프론트엔드 `ajaxRequest()` 함수는 JSON 응답을 기대 (`response.json()`)
   - HTML 리다이렉트 응답을 JSON으로 파싱 시도하여 에러 발생

2. **readonly 필드**: `index.html:77-78`에서 `pubmed_query` textarea에 `readonly` 속성 적용
   - 사용자가 AI 생성 쿼리를 확인/수정할 수 없음

3. **이메일 미발송**: `routes.py`의 `/run-now/{subscription_id}` 엔드포인트에서 이메일 서비스 호출 없음

### 1.2 해결 방안

1. **버그 수정**: `/subscribe` 엔드포인트에서 Accept 헤더 기반 JSON/Redirect 응답 분기
2. **UX 개선**: `pubmed_query` 필드를 편집 가능하게 변경
3. **기능 완성**: 즉시 실행 시 이메일 발송 통합
4. **품질 향상**: AI 프롬프트 개선으로 MeSH term + free-text 표준 쿼리 생성

### 1.3 범위 (Scope)

**대상 파일:**

| 파일 | 경로 | 변경 내용 |
|------|------|-----------|
| routes.py | src/pubmed_subs/api/routes.py | JSON 응답 분기, 이메일 통합 |
| index.html | src/pubmed_subs/templates/index.html | readonly 제거, 쿼리 편집 UI |
| ollama_service.py | src/pubmed_subs/services/ollama_service.py | MeSH 프롬프트 개선 |
| email_service.py | src/pubmed_subs/services/email_service.py | (기존 활용) |

---

## 2. 환경 (Environment)

### 2.1 기술 스택

- **Backend**: FastAPI (Python 3.9+)
- **Frontend**: Jinja2 Templates + Vanilla JavaScript
- **스타일링**: TailwindCSS
- **AI 서비스**: Ollama (로컬, gemma3 모델)
- **이메일**: Gmail API (OAuth 2.0)
- **외부 API**: NCBI Entrez (PubMed)

### 2.2 관련 파일

| 파일 | 경로 | 역할 |
|------|------|------|
| routes.py | src/pubmed_subs/api/routes.py | API 엔드포인트 정의 |
| index.html | src/pubmed_subs/templates/index.html | 메인 페이지 UI |
| ollama_service.py | src/pubmed_subs/services/ollama_service.py | AI 쿼리 생성 |
| email_service.py | src/pubmed_subs/services/email_service.py | 이메일 발송 |
| pubmed_service.py | src/pubmed_subs/services/pubmed_service.py | PubMed 검색 |

### 2.3 워크플로우

**기대되는 사용자 플로우:**

```
1. 사용자가 자연어로 검색 요청 입력
   ↓
2. "AI 쿼리 생성" 클릭
   ↓
3. AI가 MeSH term + free-text keywords 쿼리 생성
   ↓
4. 생성된 쿼리가 편집 가능한 필드에 표시
   ↓
5. 사용자가 쿼리 확인/수정
   ↓
6. "즉시 실행" 클릭
   ↓
7. PubMed 검색 실행 + 결과 이메일 발송
```

---

## 3. 가정 (Assumptions)

### 3.1 기술적 가정

- **ASM-001**: `wants_json_response()` 헬퍼 함수가 routes.py에 이미 정의되어 있음
- **ASM-002**: `email_service.py`에 `send_articles_email()` 메서드가 구현되어 있음
- **ASM-003**: Gmail OAuth 인증이 설정되어 있음 (token.json 존재)
- **ASM-004**: Ollama 서비스가 `http://localhost:11434`에서 실행 중

### 3.2 비즈니스 가정

- **ASM-005**: 사용자는 PubMed MeSH term 형식의 쿼리를 이해하거나 학습할 의향이 있음
- **ASM-006**: 이메일 발송은 구독자의 email 필드로 진행
- **ASM-007**: 즉시 실행 결과는 새 논문만 발송 (이전 검색 이력 제외)

---

## 4. 요구사항 (Requirements) - EARS 형식

### 4.1 기능 요구사항 (Functional Requirements)

#### FR-001: /subscribe 엔드포인트 JSON 응답 지원 (버그 수정)

**WHEN** 클라이언트가 `/subscribe` POST 요청 시 Accept 헤더가 `application/json`인 경우
**THEN** 시스템은 다음 JSON 응답을 반환해야 한다:
- 성공 시: `{"success": true, "subscription_id": <id>, "message": "구독이 생성되었습니다"}`
- 실패 시: `{"success": false, "message": "<에러 메시지>"}`

**WHEN** Accept 헤더가 `application/json`이 아닌 경우
**THEN** 시스템은 기존과 동일하게 `RedirectResponse(url="/", status_code=303)`를 반환해야 한다.

#### FR-002: PubMed 쿼리 필드 편집 가능

**시스템은 항상** AI 생성 쿼리 표시 필드를 편집 가능하게 해야 한다.

**WHEN** AI 쿼리가 생성되어 필드에 표시되면
**THEN** 사용자가 해당 쿼리를 직접 수정할 수 있어야 한다
**AND** 수정된 쿼리가 "즉시 실행" 시 사용되어야 한다.

#### FR-003: MeSH term + free-text 표준 쿼리 생성

**WHEN** 사용자가 자연어로 검색 요청을 입력하고 "AI 쿼리 생성"을 클릭하면
**THEN** AI는 다음 형식의 PubMed 쿼리를 생성해야 한다:

```
(MeSH term[MeSH]) AND (MeSH term[MeSH]) AND (free-text keyword OR synonym)
```

**예시:**
- 입력: "당뇨병 환자의 심혈관 위험 감소에 대한 최신 연구"
- 출력: `("Diabetes Mellitus"[MeSH]) AND ("Cardiovascular Diseases"[MeSH] OR "Heart Disease Risk Factors"[MeSH]) AND (risk reduction OR prevention) AND ("2020"[Date - Publication] : "3000"[Date - Publication])`

#### FR-004: 즉시 실행 시 이메일 발송

**WHEN** 사용자가 "즉시 실행" 버튼을 클릭하고 새 논문이 검색되면
**THEN** 시스템은 다음을 수행해야 한다:
1. 검색된 논문 목록을 지정된 이메일 주소로 발송
2. 발송 성공/실패 여부를 응답에 포함

**응답 포맷:**
```json
{
  "success": true,
  "message": "새 논문 5건 검색됨",
  "email_sent": true,
  "articles": [...]
}
```

#### FR-005: 쿼리 편집 시 미리보기 갱신

**WHEN** 사용자가 PubMed 쿼리 필드를 수정하면
**THEN** "미리보기" 버튼 클릭 시 수정된 쿼리로 예상 결과 수를 조회해야 한다.

### 4.2 비기능 요구사항 (Non-Functional Requirements)

#### NFR-001: 하위 호환성

**시스템은 항상** 기존 Form 제출 방식(HTML redirect)을 유지해야 한다.
- AJAX가 아닌 일반 폼 제출 시 기존처럼 동작

#### NFR-002: 에러 복구

**WHEN** 이메일 발송에 실패하더라도
**THEN** 논문 검색 및 저장은 성공 처리되어야 한다
**AND** 응답에 `email_sent: false`와 에러 메시지가 포함되어야 한다.

#### NFR-003: 쿼리 검증

**시스템은 항상** 빈 쿼리 또는 문법적으로 잘못된 쿼리 제출을 방지해야 한다.

### 4.3 제약 사항 (Constraints)

#### CON-001: 기존 AJAX 패턴 활용

시스템은 SPEC-BUTTON-AJAX-001에서 구현된 `ajaxRequest()` 함수를 활용해야 한다.

#### CON-002: Gmail API 의존성

이메일 발송은 기존 Gmail OAuth 인증 기반으로 구현해야 한다.

---

## 5. 명세 (Specifications)

### 5.1 /subscribe 엔드포인트 수정

**현재 코드** (`routes.py:86-110`):

```python
@router.post("/subscribe")
async def subscribe(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    natural_query: str = Form(...),
    pubmed_query: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        subscription = Subscription(...)
        db.add(subscription)
        await db.commit()
        await db.refresh(subscription)
        return RedirectResponse(url="/", status_code=303)  # 문제 지점
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"구독 추가 실패: {str(e)}") from e
```

**수정된 코드:**

```python
@router.post("/subscribe")
async def subscribe(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    natural_query: str = Form(...),
    pubmed_query: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        subscription = Subscription(
            name=name,
            email=email,
            natural_query=natural_query,
            pubmed_query=pubmed_query,
            is_active=True,
        )
        db.add(subscription)
        await db.commit()
        await db.refresh(subscription)

        # Accept 헤더 기반 응답 분기
        if wants_json_response(request):
            return {
                "success": True,
                "subscription_id": subscription.id,
                "message": "구독이 생성되었습니다"
            }
        return RedirectResponse(url="/", status_code=303)
    except Exception as e:
        if wants_json_response(request):
            raise HTTPException(status_code=500, detail=f"구독 추가 실패: {str(e)}") from e
        raise HTTPException(status_code=500, detail=f"구독 추가 실패: {str(e)}") from e
```

### 5.2 index.html 쿼리 필드 수정

**현재 코드** (`index.html:77-78`):

```html
<textarea id="pubmed_query" name="pubmed_query" rows="3" readonly
    class="block w-full px-4 py-3 bg-gray-50 border ...">
</textarea>
```

**수정된 코드:**

```html
<textarea id="pubmed_query" name="pubmed_query" rows="3"
    class="block w-full px-4 py-3 bg-white border ..."
    placeholder="AI가 생성한 쿼리를 확인하고 필요시 수정하세요">
</textarea>
```

### 5.3 AI 프롬프트 개선

**현재 OllamaService 프롬프트:**

```
자연어 질문을 PubMed 검색 쿼리로 변환해주세요.
```

**개선된 프롬프트:**

```
당신은 PubMed 검색 전문가입니다. 사용자의 자연어 질문을 정확한 PubMed 검색 쿼리로 변환해주세요.

## 쿼리 작성 규칙:
1. MeSH (Medical Subject Headings) 용어를 우선 사용하세요
2. MeSH 용어는 [MeSH] 태그를 붙여주세요
3. 자유 텍스트 키워드는 동의어를 OR로 연결하세요
4. 최신 연구를 위해 날짜 필터를 추가하세요 (기본: 최근 5년)
5. 논리 연산자(AND, OR, NOT)를 적절히 사용하세요

## 출력 형식:
- pubmed_query: 생성된 PubMed 쿼리
- explanation: 쿼리 구조 설명 (한국어)
- mesh_terms: 사용된 MeSH 용어 목록

## 예시:
입력: "당뇨병 환자의 심혈관 위험에 대한 최신 연구"
출력:
{
  "pubmed_query": "(\"Diabetes Mellitus\"[MeSH]) AND (\"Cardiovascular Diseases\"[MeSH] OR \"Heart Disease Risk Factors\"[MeSH]) AND (\"2020\"[Date - Publication] : \"3000\"[Date - Publication])",
  "explanation": "당뇨병(Diabetes Mellitus)과 심혈관 질환(Cardiovascular Diseases) MeSH 용어를 조합하고, 2020년 이후 출판물로 제한했습니다.",
  "mesh_terms": ["Diabetes Mellitus", "Cardiovascular Diseases", "Heart Disease Risk Factors"]
}

사용자 질문: {natural_query}
```

### 5.4 이메일 발송 통합

**run_now 엔드포인트 수정** (`routes.py:113-210`):

이메일 발송 로직 추가:

```python
# 기존 코드 끝 부분 (논문 저장 후)
subscription.last_run_at = datetime.utcnow()
await db.commit()

# 이메일 발송 추가
email_sent = False
email_error = None
if new_articles:
    try:
        from pubmed_subs.services.email_service import EmailService
        email_service = EmailService()
        await email_service.send_articles_email(
            to_email=subscription.email,
            subscription_name=subscription.name,
            articles=new_articles
        )
        email_sent = True
    except Exception as e:
        email_error = str(e)

return {
    "success": True,
    "message": f"새 논문 {len(new_articles)}건 검색됨",
    "email_sent": email_sent,
    "email_error": email_error,
    "articles": [...]
}
```

---

## 6. 추적성 (Traceability)

### 6.1 요구사항-파일 매핑

| 요구사항 ID | 관련 파일 | 변경 유형 |
|-------------|-----------|-----------|
| FR-001 | routes.py | 수정 |
| FR-002 | index.html | 수정 |
| FR-003 | ollama_service.py | 수정 |
| FR-004 | routes.py, email_service.py | 수정, 활용 |
| FR-005 | index.html | 수정 |
| NFR-001 | routes.py | 유지 |
| NFR-002 | routes.py | 신규 |

### 6.2 테스트 매핑

| 요구사항 ID | 테스트 시나리오 |
|-------------|-----------------|
| FR-001 | TC-001: JSON 응답 반환 확인 |
| FR-002 | TC-002: 쿼리 필드 편집 확인 |
| FR-003 | TC-003: MeSH 쿼리 생성 확인 |
| FR-004 | TC-004: 이메일 발송 확인 |
| FR-005 | TC-005: 미리보기 갱신 확인 |

### 6.3 SPEC 간 관계

- **선행 SPEC**: SPEC-BUTTON-FORM-001 (Form AJAX 전환)
- **선행 SPEC**: SPEC-BUTTON-AJAX-001 (AJAX 버튼 개선)
- **본 SPEC**: 위 SPEC들에서 구현된 인프라를 활용하여 워크플로우 완성

---

## 7. 참고 자료 (References)

- PubMed 검색 문법: https://pubmed.ncbi.nlm.nih.gov/help/
- MeSH Database: https://www.ncbi.nlm.nih.gov/mesh/
- Gmail API 문서: https://developers.google.com/gmail/api
- Ollama API 문서: https://ollama.ai/docs/api
