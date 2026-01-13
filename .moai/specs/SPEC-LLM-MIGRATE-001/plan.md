# SPEC-LLM-MIGRATE-001: 구현 계획

## 메타데이터

| 필드 | 값 |
|------|-----|
| SPEC ID | SPEC-LLM-MIGRATE-001 |
| 관련 문서 | spec.md, acceptance.md |
| 추정 복잡도 | Medium |

---

## 1. 구현 전략

### 1.1 접근 방식

**점진적 마이그레이션 전략**을 채택합니다:

1. OpenAI-compatible API 클라이언트 구현
2. 기존 코드 최소 변경으로 API 교체
3. 설정 기반으로 Ollama/llama.cpp 전환 가능하도록 설계

### 1.2 아키텍처 변경

```
[현재]
OllamaService → Ollama API → gemma3 모델

[목표]
LLMService → OpenAI-compatible API → gpt-oss-120b 모델
```

---

## 2. 마일스톤

### 마일스톤 1: 설정 구조 변경 (Priority: High)

**목표**: 새 LLM 서버 연결을 위한 설정 구조 수립

**작업 항목**:
- [x] config.py에 새 설정 변수 추가
  - `llm_base_url`: llama.cpp 서버 주소
  - `llm_model`: 사용할 모델명
  - `llm_api_type`: API 유형 (openai/ollama)
- [x] .env.example 업데이트
- [x] 기존 Ollama 설정과 병행 운영 가능하도록 구성

**설정 스키마**:
```python
# 새 설정 변수
llm_base_url: str = "http://10.10.153.48:5100"
llm_model: str = "gpt-oss-120b"
llm_api_type: str = "openai"  # "openai" 또는 "ollama"
llm_timeout: float = 120.0
llm_temperature: float = 0.3
llm_max_tokens: int = 1024
```

**완료 조건**: 설정 로드 및 검증 테스트 통과

---

### 마일스톤 2: API 클라이언트 구현 (Priority: High)

**목표**: OpenAI-compatible API 호출 로직 구현

**작업 항목**:
- [x] `_generate` 메서드 수정
  - OpenAI chat completions 형식으로 요청 구성
  - messages 배열 구조로 프롬프트 변환
  - 응답에서 content 추출 로직 구현
- [x] 요청/응답 형식 변환 유틸리티 작성

**코드 변경 핵심**:

```python
# 현재 Ollama API 호출
async def _generate(self, prompt: str, model: str) -> str:
    response = await client.post(
        f"{self.base_url}/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.3, "num_predict": 1024}
        }
    )
    return data.get("response", "")

# 목표 OpenAI-compatible API 호출
async def _generate(self, prompt: str) -> str:
    response = await client.post(
        f"{self.base_url}/v1/chat/completions",
        json={
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 1024,
            "stream": False
        }
    )
    return data["choices"][0]["message"]["content"]
```

**완료 조건**: 기본 API 호출 및 응답 파싱 테스트 통과

---

### 마일스톤 3: 헬스체크 업데이트 (Priority: Medium)

**목표**: llama.cpp 서버 상태 확인 로직 구현

**작업 항목**:
- [x] `check_health` 메서드 수정
  - `/v1/models` 또는 `/health` 엔드포인트 호출
  - 응답 상태 코드 확인
  - 타임아웃 처리

**코드 변경**:
```python
# 현재
async def check_health(self) -> bool:
    response = await client.get(f"{self.base_url}/api/tags")
    return response.status_code == 200

# 목표
async def check_health(self) -> bool:
    response = await client.get(f"{self.base_url}/v1/models")
    return response.status_code == 200
```

**완료 조건**: 헬스체크 성공/실패 케이스 테스트 통과

---

### 마일스톤 4: 에러 처리 강화 (Priority: Medium)

**목표**: 안정적인 에러 처리 및 graceful degradation

**작업 항목**:
- [x] HTTP 에러 처리 (4xx, 5xx)
- [x] 타임아웃 처리
- [x] 응답 형식 검증
- [x] 재시도 로직 (선택) - 503 에러 지수 백오프 재시도 구현

**에러 처리 패턴**:
```python
try:
    response = await client.post(...)
    response.raise_for_status()
except httpx.TimeoutException:
    raise LLMTimeoutError("LLM 서버 응답 시간 초과")
except httpx.HTTPStatusError as e:
    raise LLMAPIError(f"LLM API 오류: {e.response.status_code}")
except KeyError:
    # graceful degradation
    return default_response
```

**완료 조건**: 에러 시나리오 테스트 통과

---

### 마일스톤 5: 테스트 업데이트 (Priority: High)

**목표**: 새 API 형식에 맞는 테스트 케이스 작성

**작업 항목**:
- [x] 모킹 응답 형식 업데이트
- [x] 쿼리 생성 테스트
- [x] 번역 테스트
- [x] 헬스체크 테스트
- [x] 에러 처리 테스트

**완료 조건**: 전체 테스트 통과, 커버리지 85% 이상

---

### 마일스톤 6: 통합 테스트 및 검증 (Priority: High)

**목표**: 실제 llama.cpp 서버와 통합 검증

**작업 항목**:
- [x] 실제 서버 연결 테스트
- [x] 쿼리 생성 품질 검증
- [x] 번역 품질 검증
- [x] 성능 측정 (응답 시간) - 약 8초 내외

**완료 조건**: 실제 서버와 end-to-end 테스트 통과

---

## 3. 기술 설계

### 3.1 프롬프트 구조 변경

Ollama API는 단일 prompt 문자열을 사용하지만, OpenAI API는 messages 배열을 사용합니다.

**프롬프트 변환 전략**:
```python
# 현재 프롬프트 (단일 문자열)
prompt = """당신은 PubMed 검색 전문가입니다.
사용자의 자연어 요청을 정확한 PubMed 검색 쿼리로 변환해주세요.
...
## 사용자 요청:
{natural_query}
"""

# OpenAI 형식 (messages 배열)
messages = [
    {
        "role": "system",
        "content": "당신은 PubMed 검색 전문가입니다. 사용자의 자연어 요청을 정확한 PubMed 검색 쿼리로 변환해주세요..."
    },
    {
        "role": "user",
        "content": natural_query
    }
]
```

### 3.2 응답 파싱

**응답 추출 경로**:
```python
# Ollama
content = response.json()["response"]

# OpenAI-compatible
content = response.json()["choices"][0]["message"]["content"]
```

### 3.3 설정 구조

```python
class Settings(BaseSettings):
    # 기존 Ollama 설정 (하위호환성)
    ollama_base_url: str = "http://localhost:11434"
    ollama_query_model: str = "gemma3:27b"
    ollama_translate_model: str = "gemma3:12b"

    # 새 LLM 설정
    llm_base_url: str = "http://10.10.153.48:5100"
    llm_model: str = "gpt-oss-120b"
    llm_api_type: str = "openai"  # "openai" | "ollama"
    llm_timeout: float = 120.0
    llm_temperature: float = 0.3
    llm_max_tokens: int = 1024
```

---

## 4. 위험 관리

### 4.1 네트워크 연결

**위험**: 외부 서버(10.10.153.48) 연결 불안정
**완화**:
- 타임아웃 설정 (120초)
- 연결 실패 시 명확한 에러 메시지
- 헬스체크 API 제공

### 4.2 응답 형식 불일치

**위험**: llama.cpp 서버 응답이 예상과 다를 수 있음
**완화**:
- 응답 검증 로직 추가
- KeyError 등 예외 처리
- 기본값 반환으로 graceful degradation

### 4.3 모델 출력 품질

**위험**: gpt-oss-120b 출력이 gemma3와 다를 수 있음
**완화**:
- 프롬프트 튜닝 테스트
- 출력 형식 검증 (QUERY:, EXPLANATION: 등)
- 필요시 프롬프트 조정

---

## 5. 추적성

```
[SPEC-LLM-MIGRATE-001]
├── plan.md (이 문서)
│   ├── 마일스톤 1 → [REQ-U03] 환경설정
│   ├── 마일스톤 2 → [REQ-E01], [REQ-E02] API 호출
│   ├── 마일스톤 3 → [REQ-E04] 헬스체크
│   ├── 마일스톤 4 → [REQ-E03], [REQ-S01], [REQ-S02] 에러처리
│   └── 마일스톤 5-6 → 검증
├── spec.md → 요구사항 정의
└── acceptance.md → 인수 기준
```

---

## 6. 다음 단계

1. `/moai:2-run SPEC-LLM-MIGRATE-001` 명령으로 TDD 구현 시작
2. expert-backend 에이전트에서 구현 수행
3. 구현 완료 후 `/moai:3-sync SPEC-LLM-MIGRATE-001`로 문서 동기화
