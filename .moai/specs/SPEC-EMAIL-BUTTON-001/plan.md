# SPEC-EMAIL-BUTTON-001: 구현 계획

## 메타데이터

| 항목 | 값 |
|------|------|
| SPEC ID | SPEC-EMAIL-BUTTON-001 |
| 제목 | 일회성 이메일 발송 버튼 추가 |
| 상태 | Planned |

---

## 1. 마일스톤 개요

### Primary Goals (핵심 목표)

1. **Milestone 1**: API 엔드포인트 구현 (`/send-email-once`)
2. **Milestone 2**: UI 버튼 추가 및 이벤트 핸들러 구현
3. **Milestone 3**: 테스트 케이스 작성 및 검증

### Secondary Goals (부가 목표)

4. **Milestone 4**: 에러 처리 및 타임아웃 재시도 로직 개선

### Optional Goals (선택적 목표)

5. **Milestone 5**: 발송 이력 로깅 (향후 확장)

---

## 2. 상세 마일스톤

### Milestone 1: API 엔드포인트 구현

**우선순위**: High

**목표**: `/send-email-once` POST 엔드포인트 생성

**구현 작업**:

1. `src/pubmed_subs/api/routes.py`에 새 엔드포인트 추가
2. 요청 파라미터 검증 로직 구현
3. 기존 `/search-once` 로직 재사용하여 논문 검색
4. EmailService.send_articles() 호출하여 이메일 발송
5. JSON 응답 반환

**기술적 접근**:

```python
@app.post("/send-email-once")
async def send_email_once(
    email: str = Form(...),
    pubmed_query: str = Form(...),
    name: str = Form(default="일회성 검색"),
):
    # 1. 이메일 형식 검증
    # 2. PubMed 검색 수행
    # 3. AI 번역 수행
    # 4. EmailService로 발송
    # 5. 결과 반환
```

**의존성**:

- PubMedService (검색)
- OllamaService (번역)
- EmailService (발송)

**완료 기준**:

- 엔드포인트가 성공적으로 이메일 발송
- 에러 시 적절한 응답 코드 반환
- 구독 레코드가 생성되지 않음

---

### Milestone 2: UI 버튼 추가

**우선순위**: High

**목표**: "이메일 발송" 버튼을 폼에 추가하고 AJAX 동작 구현

**구현 작업**:

1. `src/pubmed_subs/templates/index.html` 수정
2. "이메일 발송" 버튼 HTML 추가 (line 98-115 영역)
3. JavaScript 이벤트 핸들러 추가
4. 로딩 상태 및 진행 메시지 구현

**UI 배치**:

현재 버튼 영역 구조:
```
┌──────────────────────────────────────────┐
│  [즉시 실행]  [구독하기]                    │
└──────────────────────────────────────────┘
```

변경 후:
```
┌──────────────────────────────────────────┐
│  [즉시 실행]  [이메일 발송]  [구독하기]      │
└──────────────────────────────────────────┘
```

**JavaScript 구현**:

- 기존 `ajaxRequest()` 유틸리티 활용
- `setLoadingWithProgress()` 함수로 로딩 상태 표시
- 진행 메시지: "검색 중...", "논문을 분석하고 있습니다...", "이메일 발송 중..."

**완료 기준**:

- 버튼이 올바른 위치에 표시됨
- 클릭 시 API 호출 및 결과 표시
- 로딩 상태 동안 중복 클릭 방지

---

### Milestone 3: 테스트 케이스 작성

**우선순위**: High

**목표**: 엔드포인트 및 UI 동작 검증 테스트 작성

**테스트 시나리오**:

1. **정상 케이스**: 유효한 이메일과 쿼리로 발송 성공
2. **이메일 누락**: 400 에러 반환
3. **쿼리 누락**: 400 에러 반환
4. **유효하지 않은 이메일**: 400 에러 반환
5. **검색 결과 없음**: 404 에러 반환
6. **Gmail API 오류**: 500 에러 반환

**테스트 파일**: `tests/test_routes.py`

**완료 기준**:

- 모든 테스트 케이스 통과
- 커버리지 85% 이상 유지

---

### Milestone 4: 에러 처리 개선

**우선순위**: Medium

**목표**: 타임아웃 및 에러 시 사용자 경험 개선

**구현 작업**:

1. 120초 타임아웃 설정
2. 타임아웃 시 재시도 옵션 제공 (`showRetryableToast`)
3. Gmail API 에러 시 사용자 친화적 메시지

**에러 메시지 맵핑**:

| 에러 유형 | 사용자 메시지 |
|-----------|---------------|
| 타임아웃 | "이메일 발송에 시간이 오래 걸리고 있습니다. 다시 시도하시겠습니까?" |
| Gmail 인증 실패 | "Gmail 인증이 필요합니다. 관리자에게 문의하세요." |
| 네트워크 오류 | "네트워크 오류가 발생했습니다. 다시 시도해주세요." |
| 검색 결과 없음 | "검색 결과가 없습니다. 쿼리를 수정해주세요." |

**완료 기준**:

- 모든 에러 상황에 적절한 메시지 표시
- 재시도 기능 동작 확인

---

## 3. 기술적 접근

### 아키텍처 설계

```
┌─────────────┐    POST     ┌──────────────┐
│   Frontend  │ ─────────→  │ /send-email  │
│  (index.html)│ ←───────── │   -once      │
└─────────────┘    JSON     └──────┬───────┘
                                   │
                    ┌──────────────┼──────────────┐
                    ▼              ▼              ▼
             ┌───────────┐  ┌───────────┐  ┌───────────┐
             │ PubMed    │  │ Ollama    │  │ Email     │
             │ Service   │  │ Service   │  │ Service   │
             └───────────┘  └───────────┘  └───────────┘
```

### 코드 재사용

- `/search-once` 엔드포인트 로직 참조
- `run_subscription()` 함수의 검색 및 번역 로직 재사용
- EmailService.send_articles() 그대로 사용

### 보안 고려사항

- 이메일 형식 검증 (정규식)
- Rate limiting 고려 (향후)
- XSS 방지 (Jinja2 자동 이스케이프)

---

## 4. 리스크 및 대응

| 리스크 | 영향도 | 대응 방안 |
|--------|--------|-----------|
| Gmail API 인증 만료 | High | 토큰 자동 갱신 로직 확인 |
| AI 번역 지연 | Medium | 타임아웃 및 재시도 구현 |
| 이메일 발송 실패 | Medium | 명확한 에러 메시지 제공 |

---

## 5. 의존성

### 내부 의존성

- `EmailService` (services/email_service.py)
- `PubMedService` (services/pubmed_service.py)
- `OllamaService` (services/ollama_service.py)

### 외부 의존성

- Gmail API (OAuth 2.0)
- NCBI Entrez API
- Ollama API

---

## 6. 추적성

| 마일스톤 | 관련 요구사항 | 테스트 |
|----------|---------------|--------|
| Milestone 1 | REQ-004, REQ-007 | test_send_email_once_* |
| Milestone 2 | REQ-001~006 | test_send_email_button_* |
| Milestone 3 | 전체 | 전체 테스트 |
| Milestone 4 | NFR-001, NFR-002 | test_timeout_*, test_error_* |

---

## 7. 관련 문서

- [spec.md](./spec.md): 상세 명세
- [acceptance.md](./acceptance.md): 인수 기준
