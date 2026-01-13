# PubmedSubs 프로젝트 구조

## 디렉토리 개요

```
PubmedSubs/
├── .claude/                    # Claude Code 설정
│   ├── agents/                 # AI 에이전트 정의
│   └── skills/                 # 스킬 모듈
├── .moai/                      # MoAI-ADK 프로젝트 설정
│   ├── config/                 # 설정 파일
│   ├── project/                # 프로젝트 문서
│   ├── specs/                  # 기능 명세서
│   └── logs/                   # 실행 로그
├── src/                        # 소스 코드
│   └── pubmed_subs/            # 메인 패키지
│       ├── api/                # FastAPI 라우트
│       ├── models/             # SQLAlchemy 모델
│       ├── services/           # 비즈니스 로직
│       ├── templates/          # Jinja2 HTML 템플릿
│       └── static/             # 정적 파일 (CSS)
├── tests/                      # 테스트 코드
├── pyproject.toml              # 프로젝트 메타데이터
├── .env                        # 환경 변수 (비공개)
├── .env.example                # 환경 변수 예시
└── README.md                   # 프로젝트 설명서
```

---

## 핵심 디렉토리 설명

### src/pubmed_subs/

메인 애플리케이션 패키지입니다. 모든 핵심 기능이 이 디렉토리에 포함됩니다.

**파일 목록**:
- `__init__.py`: 패키지 초기화
- `main.py`: FastAPI 애플리케이션 진입점
- `config.py`: 환경 설정 관리

### src/pubmed_subs/api/

FastAPI 라우터와 API 엔드포인트를 정의합니다.

**파일 목록**:
- `__init__.py`: 패키지 초기화
- `routes.py`: 웹 라우트 및 API 엔드포인트 정의

**주요 엔드포인트**:

| 메서드 | 경로 | 설명 |
|--------|------|------|
| GET | `/` | 메인 페이지 (구독 목록) |
| POST | `/generate-query` | 자연어 → PubMed 쿼리 변환 |
| POST | `/preview-search` | 검색 결과 미리보기 |
| POST | `/subscribe` | 새 구독 생성 |
| POST | `/run-now/{id}` | 구독 즉시 실행 |
| POST | `/cancel/{id}` | 구독 비활성화 |
| POST | `/delete/{id}` | 구독 완전 삭제 |
| POST | `/activate/{id}` | 구독 재활성화 |
| GET | `/articles/{id}` | 논문 목록 조회 |
| GET | `/health` | 서비스 상태 확인 |

### src/pubmed_subs/models/

SQLAlchemy ORM 모델을 정의합니다.

**파일 목록**:
- `__init__.py`: 패키지 초기화
- `database.py`: 데이터베이스 연결 및 세션 관리
- `subscription.py`: 데이터 모델 정의

**데이터베이스 모델**:

#### Subscription (구독 정보)

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Integer | 기본 키 |
| name | String(200) | 구독 이름 |
| email | String(200) | 수신 이메일 주소 |
| natural_query | Text | 사용자 자연어 쿼리 |
| pubmed_query | Text | 생성된 PubMed 쿼리 |
| is_active | Boolean | 활성화 상태 |
| created_at | DateTime | 생성 시간 |
| updated_at | DateTime | 수정 시간 |
| last_run_at | DateTime | 마지막 실행 시간 |

#### Article (논문 정보)

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Integer | 기본 키 |
| subscription_id | Integer | 구독 외래 키 |
| pmid | String(20) | PubMed ID |
| title | Text | 논문 제목 |
| authors | Text | 저자 목록 |
| journal | String(500) | 저널명 |
| pub_date | String(50) | 출판 날짜 |
| abstract_en | Text | 영문 초록 |
| abstract_ko | Text | 한글 요약 |
| doi | String(100) | DOI |
| url | String(500) | PubMed URL |

#### SearchHistory (검색 이력)

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Integer | 기본 키 |
| subscription_id | Integer | 구독 외래 키 |
| pmid | String(20) | PubMed ID |
| searched_at | DateTime | 검색 시간 |

### src/pubmed_subs/services/

비즈니스 로직을 처리하는 서비스 클래스입니다.

**파일 목록**:
- `__init__.py`: 패키지 초기화
- `ollama_service.py`: Ollama AI 연동 (쿼리 생성, 번역)
- `pubmed_service.py`: NCBI PubMed API 연동
- `email_service.py`: Gmail API 이메일 발송
- `scheduler_service.py`: APScheduler 스케줄링

**서비스 클래스 역할**:

#### OllamaService

- `generate_pubmed_query()`: 자연어 → PubMed 쿼리 변환
- `translate_abstract()`: 영문 초록 → 한글 요약
- `check_health()`: Ollama 서비스 상태 확인

#### PubMedService

- `get_article_count()`: 검색 결과 논문 수 조회
- `search()`: 논문 검색 (PMID 목록 반환)
- `fetch_articles()`: 논문 상세 정보 조회

#### EmailService

- `send_articles()`: 논문 이메일 발송
- Gmail OAuth 인증 처리

#### SchedulerService

- `start()`: 스케줄러 시작
- `stop()`: 스케줄러 중지
- 매일 정해진 시간에 활성 구독 실행

### src/pubmed_subs/templates/

Jinja2 HTML 템플릿 파일입니다.

**파일 목록**:
- `base.html`: 기본 레이아웃 템플릿
- `index.html`: 메인 페이지 (구독 목록, 검색 폼)
- `articles.html`: 논문 목록 페이지

### src/pubmed_subs/static/

CSS 등 정적 파일을 저장합니다.

---

## 설정 파일

### pyproject.toml

프로젝트 메타데이터, 의존성, 빌드 설정을 정의합니다.

**주요 섹션**:
- `[project]`: 프로젝트 정보 (이름, 버전, 설명)
- `[project.dependencies]`: 런타임 의존성
- `[project.optional-dependencies]`: 개발 의존성
- `[project.scripts]`: CLI 진입점 (`pubmed-subs`)
- `[tool.ruff]`: 코드 린터 설정
- `[tool.pytest]`: 테스트 설정

### .env

환경 변수를 저장합니다 (Git에서 제외).

**설정 항목**:
- `DEBUG`: 디버그 모드
- `HOST`, `PORT`: 서버 바인딩
- `DATABASE_URL`: 데이터베이스 연결 문자열
- `ENTREZ_API_KEY`, `ENTREZ_EMAIL`: NCBI API 인증
- `OLLAMA_BASE_URL`, `OLLAMA_QUERY_MODEL`, `OLLAMA_TRANSLATE_MODEL`: Ollama 설정
- `SUBSCRIPTION_HOUR`, `SUBSCRIPTION_MINUTE`: 스케줄 시간

---

## 모듈 관계도

```
main.py (진입점)
    │
    ├── config.py (설정 로드)
    │
    ├── api/routes.py (라우터)
    │       │
    │       ├── models/subscription.py (데이터 모델)
    │       │       │
    │       │       └── models/database.py (DB 연결)
    │       │
    │       └── services/
    │               ├── ollama_service.py (AI 처리)
    │               ├── pubmed_service.py (논문 검색)
    │               └── email_service.py (이메일 발송)
    │
    └── services/scheduler_service.py (자동 실행)
```

---

## 데이터 흐름

### 구독 생성 흐름

1. 사용자가 자연어 쿼리 입력 (`index.html`)
2. `/generate-query` API 호출
3. `OllamaService.generate_pubmed_query()` 실행
4. PubMed 쿼리 결과 반환 및 표시
5. 사용자가 구독 정보 입력 후 제출
6. `/subscribe` API 호출
7. `Subscription` 모델에 저장

### 논문 검색 흐름

1. 스케줄러 또는 수동으로 `/run-now/{id}` 호출
2. `SearchHistory`에서 기존 PMID 조회
3. `PubMedService.search()` 실행 (중복 제외)
4. `PubMedService.fetch_articles()` 실행
5. `OllamaService.translate_abstract()` 실행
6. `Article` 모델에 저장
7. `SearchHistory` 모델에 PMID 기록
8. 이메일 발송 (선택)

---

## 테스트 구조

```
tests/
├── __init__.py
├── conftest.py           # pytest 공통 설정
├── test_api/             # API 엔드포인트 테스트
├── test_models/          # 모델 테스트
└── test_services/        # 서비스 테스트
```

**테스트 실행**:
```bash
# 전체 테스트
pytest

# 커버리지 포함
pytest --cov=pubmed_subs

# 특정 테스트
pytest tests/test_api/
```
