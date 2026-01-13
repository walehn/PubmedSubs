# PubmedSubs 기술 스택

## 기술 스택 개요

PubmedSubs는 현대적인 Python 웹 개발 기술을 기반으로 구축된 비동기 웹 애플리케이션입니다.

### 핵심 기술

| 분류 | 기술 | 버전 | 용도 |
|------|------|------|------|
| 언어 | Python | 3.9+ | 메인 개발 언어 |
| 웹 프레임워크 | FastAPI | 0.115.0+ | 비동기 REST API |
| 템플릿 | Jinja2 | 3.1.0+ | HTML 렌더링 |
| 데이터베이스 | SQLAlchemy + SQLite | 2.0+ | ORM 및 데이터 저장 |
| AI | Ollama | - | 자연어 처리, 번역 |
| 외부 API | NCBI Entrez, Gmail | - | 논문 검색, 이메일 |
| 스케줄러 | APScheduler | 3.10+ | 자동 실행 |

---

## 프레임워크 및 라이브러리 선택 이유

### FastAPI

**선택 이유**:
- **비동기 지원**: async/await 네이티브 지원으로 외부 API 호출 효율적 처리
- **자동 문서화**: OpenAPI(Swagger) 자동 생성
- **타입 검증**: Pydantic과 통합하여 런타임 타입 체크
- **높은 성능**: Starlette 기반으로 높은 처리량
- **개발 생산성**: 직관적인 라우터 데코레이터

**대안 검토**:
- Flask: 동기 기반, 대규모 비동기 처리에 부적합
- Django: 오버엔지니어링, 이 프로젝트에는 과함

### SQLAlchemy 2.0 + aiosqlite

**선택 이유**:
- **비동기 지원**: aiosqlite로 논블로킹 DB 작업
- **타입 힌트**: Mapped 어노테이션으로 타입 안전성
- **마이그레이션**: Alembic과 통합 가능
- **SQLite**: 초기 개발/소규모 배포에 적합한 경량 DB

**대안 검토**:
- SQLite (동기): 비동기 FastAPI와 부조화
- PostgreSQL: 초기에는 과한 구성, 향후 마이그레이션 가능

### Ollama

**선택 이유**:
- **로컬 실행**: 클라우드 API 비용 없음
- **다양한 모델**: gemma3, llama 등 선택 가능
- **프라이버시**: 데이터가 외부로 전송되지 않음
- **간편한 API**: REST API로 쉬운 통합

**모델 선택**:
- `gemma3:27b`: 쿼리 생성용 (높은 정확도 필요)
- `gemma3:12b`: 번역용 (빠른 응답 필요)

### Biopython (NCBI Entrez)

**선택 이유**:
- **공식 라이브러리**: NCBI에서 권장하는 Python 인터페이스
- **다양한 기능**: 검색, 상세 조회, 배치 처리 지원
- **안정성**: 오랜 기간 유지보수된 라이브러리

### Google API Python Client (Gmail)

**선택 이유**:
- **공식 SDK**: Google에서 제공하는 공식 Python 클라이언트
- **OAuth 2.0**: 보안 인증 지원
- **풍부한 기능**: 이메일 발송, 라벨 관리 등

### APScheduler

**선택 이유**:
- **경량**: Celery보다 간단한 구성
- **내장 지원**: 별도 메시지 브로커 불필요
- **유연한 스케줄링**: cron 스타일 표현식 지원

**대안 검토**:
- Celery: Redis/RabbitMQ 필요, 과한 구성
- cron: 시스템 의존성, 애플리케이션 외부

---

## 의존성 상세

### 웹 프레임워크

```
fastapi>=0.115.0        # 비동기 웹 프레임워크
uvicorn[standard]>=0.32.0  # ASGI 서버
jinja2>=3.1.0           # 템플릿 엔진
python-multipart>=0.0.12   # 폼 데이터 처리
```

### 데이터베이스

```
sqlalchemy>=2.0.0       # ORM
aiosqlite>=0.20.0       # 비동기 SQLite 드라이버
```

### HTTP 클라이언트

```
httpx>=0.27.0           # 비동기 HTTP 클라이언트 (Ollama API)
aiohttp>=3.10.0         # 대체 비동기 HTTP (일부 서비스)
```

### Gmail API

```
google-auth>=2.35.0              # Google 인증
google-auth-oauthlib>=1.2.0      # OAuth 플로우
google-api-python-client>=2.150.0  # Gmail API 클라이언트
```

### PubMed API

```
biopython>=1.84         # NCBI Entrez API
```

### 스케줄러

```
apscheduler>=3.10.0     # 작업 스케줄러
```

### 설정 관리

```
python-dotenv>=1.0.0    # .env 파일 로드
pydantic>=2.9.0         # 데이터 검증
pydantic-settings>=2.6.0  # 환경 설정 관리
```

### 개발 도구 (선택적)

```
pytest>=8.3.0           # 테스트 프레임워크
pytest-asyncio>=0.24.0  # 비동기 테스트 지원
pytest-cov>=5.0.0       # 테스트 커버리지
ruff>=0.7.0             # 린터/포매터
```

---

## 개발 환경 요구사항

### 시스템 요구사항

- **운영체제**: Linux, macOS, Windows
- **Python**: 3.9 이상
- **메모리**: 최소 4GB (Ollama 실행 시 8GB 권장)
- **저장공간**: 최소 10GB (AI 모델 포함)

### 외부 서비스

#### Ollama (필수)

로컬 AI 모델 실행을 위한 Ollama 설치가 필요합니다.

**설치 방법**:
```bash
# Linux/macOS
curl -fsSL https://ollama.ai/install.sh | sh

# 모델 다운로드
ollama pull gemma3:27b
ollama pull gemma3:12b
```

**확인**:
```bash
# Ollama 서버 실행 확인
curl http://localhost:11434/api/tags
```

#### NCBI API Key (선택)

API 호출 제한 완화를 위해 NCBI API 키를 권장합니다.

**발급 방법**:
1. https://www.ncbi.nlm.nih.gov/account/ 접속
2. 계정 생성 또는 로그인
3. Settings > API Key Management에서 발급

#### Gmail OAuth 인증 (이메일 기능)

Gmail API 사용을 위한 OAuth 설정이 필요합니다.

**설정 방법**:
1. Google Cloud Console에서 프로젝트 생성
2. Gmail API 활성화
3. OAuth 동의 화면 설정
4. OAuth 2.0 클라이언트 ID 생성 (데스크톱 앱)
5. `client_id.json` 다운로드 후 프로젝트 루트에 배치
6. 최초 실행 시 브라우저에서 인증 완료

---

## 빌드 및 배포 설정

### 로컬 개발 환경

```bash
# 가상환경 생성
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# 의존성 설치
pip install -e .

# 개발 의존성 포함
pip install -e ".[dev]"
```

### 환경 변수 설정

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집
# DEBUG=true
# HOST=0.0.0.0
# PORT=8000
# ENTREZ_API_KEY=your_api_key
# ENTREZ_EMAIL=your@email.com
# OLLAMA_BASE_URL=http://localhost:11434
# OLLAMA_QUERY_MODEL=gemma3:27b
# OLLAMA_TRANSLATE_MODEL=gemma3:12b
```

### 애플리케이션 실행

```bash
# CLI 명령어
pubmed-subs

# 또는 직접 실행
uvicorn pubmed_subs.main:app --host 0.0.0.0 --port 8000

# 개발 모드 (자동 리로드)
uvicorn pubmed_subs.main:app --reload
```

### 테스트 실행

```bash
# 전체 테스트
pytest

# 커버리지 리포트
pytest --cov=pubmed_subs --cov-report=html

# 특정 테스트 파일
pytest tests/test_services/test_ollama_service.py -v
```

### 코드 품질 검사

```bash
# 린트 검사
ruff check src/

# 자동 수정
ruff check --fix src/

# 포맷 검사
ruff format --check src/

# 자동 포맷
ruff format src/
```

---

## 배포 옵션

### Docker 배포 (권장)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
COPY src/ src/

RUN pip install .

EXPOSE 8000

CMD ["uvicorn", "pubmed_subs.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**주의**: Ollama는 별도 컨테이너 또는 호스트에서 실행해야 합니다.

### systemd 서비스 (Linux)

```ini
[Unit]
Description=PubMed Subscription Service
After=network.target

[Service]
User=pubmed
WorkingDirectory=/opt/pubmed-subs
Environment=PATH=/opt/pubmed-subs/.venv/bin
ExecStart=/opt/pubmed-subs/.venv/bin/uvicorn pubmed_subs.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

---

## 아키텍처 패턴

### Service-Oriented Architecture

각 기능을 독립적인 서비스 클래스로 분리하여 테스트 용이성과 유지보수성을 확보했습니다.

```
OllamaService    ←→  AI 처리 (쿼리 생성, 번역)
PubMedService    ←→  외부 API (NCBI)
EmailService     ←→  외부 API (Gmail)
SchedulerService ←→  시스템 스케줄링
```

### Async/Await 패턴

모든 I/O 작업은 비동기로 처리하여 동시성을 극대화했습니다.

```python
# 비동기 HTTP 호출
async with httpx.AsyncClient() as client:
    response = await client.post(url, json=data)

# 비동기 DB 작업
async with AsyncSession() as session:
    result = await session.execute(query)
```

### Repository 패턴 (향후)

현재는 라우터에서 직접 DB 작업을 수행하지만, 규모 확장 시 Repository 패턴 적용을 고려합니다.

---

## 성능 고려사항

### 병목 지점

1. **Ollama API 호출**: 논문당 2회 호출 (번역)
2. **NCBI API 호출**: 검색 + 상세 조회
3. **DB I/O**: 논문 저장

### 최적화 방안

- **배치 처리**: 여러 논문을 한 번에 조회
- **캐싱**: 반복 쿼리 결과 캐싱
- **비동기 처리**: 모든 외부 호출 비동기화
- **인덱스**: PMID, subscription_id에 인덱스 적용

---

## 보안 고려사항

### 인증 정보 관리

- `.env` 파일은 Git에서 제외
- Gmail OAuth 토큰은 로컬 저장 (`token.json`)
- API 키는 환경 변수로 관리

### 입력 검증

- Pydantic 모델로 입력 검증
- SQL Injection 방지 (SQLAlchemy ORM)
- XSS 방지 (Jinja2 자동 이스케이프)

### 권장 사항

- HTTPS 적용 (프로덕션)
- Rate Limiting 적용
- 로그 모니터링
