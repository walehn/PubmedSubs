# SPEC-LLM-MIGRATE-001: AI 모델 마이그레이션 (Ollama to llama.cpp)

## 메타데이터

| 필드 | 값 |
|------|-----|
| SPEC ID | SPEC-LLM-MIGRATE-001 |
| 제목 | AI 쿼리 모델 Ollama에서 llama.cpp 기반 gpt-oss-120b로 마이그레이션 |
| 상태 | Completed |
| 우선순위 | High |
| 생성일 | 2026-01-13 |
| 담당 | expert-backend |
| 관련 파일 | ollama_service.py, config.py, .env.example |

---

## 1. 배경 및 목적

### 1.1 현재 상태

현재 PubmedSubs는 로컬 Ollama 서버를 사용하여 AI 기능을 제공합니다:

- **서버**: `http://localhost:11434`
- **엔드포인트**: `/api/generate` (POST)
- **모델**: `gemma3:27b` (쿼리 생성), `gemma3:12b` (번역)
- **HTTP 클라이언트**: httpx.AsyncClient

### 1.2 목표 상태

외부 llama.cpp 서버로 마이그레이션하여 더 강력한 AI 모델을 활용합니다:

- **서버**: `10.10.153.48:5100`
- **API 형식**: OpenAI-compatible API
- **엔드포인트**: `/v1/chat/completions` 또는 `/v1/completions`
- **모델**: `gpt-oss-120b`

### 1.3 마이그레이션 사유

1. **모델 성능 향상**: 120B 파라미터 모델로 쿼리 생성 및 번역 품질 개선
2. **인프라 분리**: AI 서버를 별도 호스트에서 운영하여 리소스 효율성 향상
3. **확장성**: OpenAI-compatible API로 향후 다른 모델/서비스로 전환 용이

---

## 2. EARS 요구사항

### 2.1 유비쿼터스 요구사항 (Ubiquitous)

- [REQ-U01] 시스템은 **항상** LLM API 호출 시 비동기 HTTP 클라이언트를 사용해야 한다
- [REQ-U02] 시스템은 **항상** API 응답 시간이 120초를 초과하면 타임아웃 처리해야 한다
- [REQ-U03] 시스템은 **항상** 환경변수를 통해 LLM 서버 설정을 구성할 수 있어야 한다

### 2.2 이벤트 기반 요구사항 (Event-Driven)

- [REQ-E01] **WHEN** 자연어 쿼리가 입력되면 **THEN** llama.cpp 서버의 /v1/chat/completions 엔드포인트를 호출하여 PubMed 쿼리를 생성한다
- [REQ-E02] **WHEN** 영문 초록이 입력되면 **THEN** llama.cpp 서버를 호출하여 한글 요약을 생성한다
- [REQ-E03] **WHEN** LLM API 호출이 실패하면 **THEN** 적절한 에러 메시지와 함께 예외를 발생시킨다
- [REQ-E04] **WHEN** 헬스체크가 요청되면 **THEN** llama.cpp 서버의 상태를 확인하고 결과를 반환한다

### 2.3 상태 기반 요구사항 (State-Driven)

- [REQ-S01] **IF** LLM 서버가 응답하지 않으면 **THEN** 서비스는 적절한 에러 상태를 반환한다
- [REQ-S02] **IF** API 응답 형식이 예상과 다르면 **THEN** 기본값을 사용하여 graceful degradation을 수행한다

### 2.4 금지 요구사항 (Unwanted)

- [REQ-N01] 시스템은 LLM API 키나 인증 정보를 **로그에 기록하지 않아야 한다**
- [REQ-N02] 시스템은 동기식 HTTP 호출을 **사용하지 않아야 한다**

### 2.5 선택적 요구사항 (Optional)

- [REQ-O01] **가능하면** 이전 Ollama API와 새 OpenAI-compatible API를 모두 지원하는 추상화 계층을 제공한다
- [REQ-O02] **가능하면** 응답 캐싱을 통해 동일 쿼리에 대한 중복 API 호출을 방지한다

---

## 3. API 비교 분석

### 3.1 Ollama API (현재)

**요청 형식:**
```json
{
  "model": "gemma3:27b",
  "prompt": "당신은 PubMed 검색 전문가입니다...",
  "stream": false,
  "options": {
    "temperature": 0.3,
    "num_predict": 1024
  }
}
```

**응답 형식:**
```json
{
  "model": "gemma3:27b",
  "response": "QUERY: ...\nEXPLANATION: ...",
  "done": true
}
```

**헬스체크:**
- 엔드포인트: `GET /api/tags`
- 성공 조건: HTTP 200

### 3.2 OpenAI-compatible API (목표)

**요청 형식 (/v1/chat/completions):**
```json
{
  "model": "gpt-oss-120b",
  "messages": [
    {"role": "system", "content": "당신은 PubMed 검색 전문가입니다..."},
    {"role": "user", "content": "사용자 쿼리"}
  ],
  "temperature": 0.3,
  "max_tokens": 1024,
  "stream": false
}
```

**응답 형식:**
```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "model": "gpt-oss-120b",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "QUERY: ...\nEXPLANATION: ..."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 100,
    "completion_tokens": 50,
    "total_tokens": 150
  }
}
```

**헬스체크:**
- 엔드포인트: `GET /health` 또는 `GET /v1/models`
- 성공 조건: HTTP 200

---

## 4. 변경 범위

### 4.1 수정 대상 파일

| 파일 경로 | 변경 유형 | 설명 |
|-----------|-----------|------|
| `src/pubmed_subs/services/ollama_service.py` | 대규모 수정 | API 호출 로직 전면 변경 |
| `src/pubmed_subs/config.py` | 수정 | 새 설정 변수 추가 |
| `.env.example` | 수정 | 환경변수 예시 업데이트 |
| `tests/test_services.py` | 수정 | 테스트 케이스 업데이트 |

### 4.2 신규 생성 파일 (선택)

| 파일 경로 | 설명 |
|-----------|------|
| `src/pubmed_subs/services/llm_service.py` | 추상화된 LLM 서비스 (옵션) |

---

## 5. 제약사항

### 5.1 기술적 제약

- 비동기 HTTP 클라이언트(httpx) 유지
- Python 3.9+ 호환성 유지
- 기존 Pydantic 모델(QueryGenerationResult, TranslationResult) 유지

### 5.2 운영 제약

- llama.cpp 서버 `10.10.153.48:5100` 접근 가능해야 함
- 네트워크 방화벽 설정 확인 필요
- 서버 다운타임 시 대응 방안 필요

### 5.3 하위 호환성

- 기존 프롬프트 구조 유지 (쿼리 생성, 번역)
- 응답 파싱 로직 유지 (QUERY:, EXPLANATION:, SUMMARY: 등)

---

## 6. 성공 기준

1. **기능 동작**: 자연어 쿼리 생성 및 초록 번역 기능 정상 작동
2. **응답 품질**: 기존 Ollama 대비 동등 이상의 출력 품질
3. **성능**: API 응답 시간 30초 이내 (P95 기준)
4. **안정성**: 에러 핸들링 및 graceful degradation 동작
5. **테스트 커버리지**: 85% 이상 유지

---

## 7. 위험 요소

| 위험 | 영향도 | 발생 가능성 | 완화 방안 |
|------|--------|-------------|-----------|
| llama.cpp 서버 불안정 | High | Medium | 헬스체크 강화, 재시도 로직 |
| 네트워크 지연 | Medium | Medium | 타임아웃 설정 최적화 |
| 응답 형식 차이 | Medium | Low | 철저한 응답 파싱 테스트 |
| 모델 출력 품질 차이 | High | Low | 프롬프트 튜닝, A/B 테스트 |

---

## 8. 추적성 태그

```
[SPEC-LLM-MIGRATE-001]
├── [REQ-U01] → plan.md#비동기-http
├── [REQ-U02] → plan.md#타임아웃
├── [REQ-U03] → plan.md#환경설정
├── [REQ-E01] → acceptance.md#쿼리생성
├── [REQ-E02] → acceptance.md#번역
├── [REQ-E03] → acceptance.md#에러처리
├── [REQ-E04] → acceptance.md#헬스체크
├── [REQ-S01] → acceptance.md#서버불가
├── [REQ-S02] → acceptance.md#graceful-degradation
├── [REQ-N01] → acceptance.md#보안
├── [REQ-N02] → plan.md#비동기전용
├── [REQ-O01] → plan.md#추상화계층
└── [REQ-O02] → plan.md#캐싱
```
