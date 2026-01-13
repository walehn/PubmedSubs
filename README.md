# PubMed 자동 검색 및 구독 시스템

📚 의료 전문가가 관심 분야의 최신 PubMed 논문을 **자동으로 검색**하고 **한글 요약과 함께 이메일로** 받을 수 있는 시스템입니다.

## ✨ 주요 기능

1. **🤖 쿼리 자동 생성** - 자연어로 검색 요청을 입력하면 AI가 PubMed 검색 쿼리를 자동 생성
2. **🔍 PubMed 논문 검색** - 생성된 쿼리로 최신 논문 검색 (이전 검색 논문은 자동 제외)
3. **🇰🇷 초록 한글 번역** - AI가 영어 초록을 한글로 요약 (방법/결과/결론 구조화)
4. **📧 이메일 발송** - 검색 결과를 HTML 형식으로 이메일 발송
5. **⏰ 정기 구독** - 매일 아침 7시에 자동 검색 및 새 논문 알림
6. **📋 구독 관리** - 구독 추가/취소/목록 조회

## 🛠️ 기술 스택

- **웹 프레임워크**: FastAPI + Jinja2
- **데이터베이스**: SQLite + SQLAlchemy (비동기)
- **스케줄러**: APScheduler
- **AI**: llama.cpp (gpt-oss-120b) 또는 Ollama
- **이메일**: Gmail API
- **논문 검색**: NCBI E-utilities (Biopython)

## 📦 설치

### 1. 저장소 클론

```bash
git clone <repository-url>
cd PubmedSubs
```

### 2. Python 환경 설정 (3.11 이상)

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e .
```

### 3. AI 모델 설정

**기본 설정 (llama.cpp 서버)**

llama.cpp OpenAI 호환 서버가 기본으로 설정되어 있습니다. `.env` 파일에서 LLM 서버 주소를 확인하세요.

```bash
# .env 파일 설정 예시
LLM_BASE_URL=http://10.10.153.48:5100
LLM_MODEL=gpt-oss-120b
```

**대안: Ollama 사용 (로컬 실행)**

로컬에서 Ollama를 사용하려면 다음과 같이 설정합니다:

```bash
# Ollama 설치 (https://ollama.ai)
ollama pull gemma3:27b  # 쿼리 생성용
ollama pull gemma3:12b  # 번역용
ollama serve  # 서버 실행 (기본 포트: 11434)
```

### 4. Gmail API 설정

1. [Google Cloud Console](https://console.cloud.google.com) 접속
2. 새 프로젝트 생성
3. Gmail API 활성화
4. OAuth 동의 화면 구성 (테스트 사용자 추가)
5. OAuth 2.0 클라이언트 ID 생성 (데스크톱 앱)
6. JSON 다운로드 → `client_id.json`으로 저장
7. 인증 실행:

```bash
python oauth_setup.py
```

### 5. 환경 변수 설정

```bash
cp .env.example .env
# .env 파일 편집하여 API 키 등 설정
```

### 6. 실행

```bash
# 개발 모드
uvicorn pubmed_subs.main:app --reload

# 또는 CLI 명령
pubmed-subs
uv run python -m pubmed_subs.main
```

웹 브라우저에서 http://localhost:8000 접속

## 📖 사용 방법

### 웹 UI

1. 구독 이름과 이메일 주소 입력
2. 자연어로 검색 요청 작성 (예: "2024년 영상의학 AI 논문")
3. "쿼리 생성" 버튼 클릭
4. 생성된 쿼리 확인 후 "즉시 실행" 또는 "구독하기" 선택

### 구독 관리

- **논문 보기**: 해당 구독으로 검색된 논문 목록 확인
- **즉시 실행**: 수동으로 검색 실행
- **비활성화/활성화**: 정기 실행 중지/재개
- **삭제**: 구독 완전 삭제

## 📁 프로젝트 구조

```
PubmedSubs/
├── src/pubmed_subs/
│   ├── api/
│   │   └── routes.py       # API 라우터
│   ├── models/
│   │   ├── database.py     # DB 연결
│   │   └── subscription.py # 데이터 모델
│   ├── services/
│   │   ├── ollama_service.py    # AI 쿼리 생성/번역
│   │   ├── pubmed_service.py    # PubMed API
│   │   ├── email_service.py     # Gmail API
│   │   └── scheduler_service.py # 정기 실행
│   ├── templates/          # Jinja2 템플릿
│   ├── static/css/         # 스타일시트
│   ├── config.py           # 설정 관리
│   └── main.py             # 애플리케이션 진입점
├── tests/                  # 테스트 코드
├── pyproject.toml          # 프로젝트 설정
├── .env.example            # 환경 변수 예시
└── oauth_setup.py          # Gmail 인증 스크립트
```

## 🧪 테스트

```bash
pip install -e ".[dev]"
pytest
```

## 📄 라이선스

MIT License

## 👨‍⚕️ 개발자

Hokun Kim, M.D., Ph.D. (walehn@gmail.com)
