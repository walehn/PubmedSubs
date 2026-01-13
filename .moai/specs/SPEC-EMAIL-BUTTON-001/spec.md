# SPEC-EMAIL-BUTTON-001: 일회성 이메일 발송 버튼 추가

## 메타데이터

| 항목 | 값 |
|------|------|
| SPEC ID | SPEC-EMAIL-BUTTON-001 |
| 제목 | 일회성 이메일 발송 버튼 추가 |
| 상태 | Planned |
| 우선순위 | High |
| 생성일 | 2026-01-13 |
| 관련 SPEC | SPEC-BUTTON-AJAX-001, SPEC-RUNNOW-FIX-001 |

---

## 1. Environment (환경)

### 시스템 환경

- **프레임워크**: FastAPI 0.115+ (비동기 웹 프레임워크)
- **템플릿 엔진**: Jinja2 3.1+
- **언어**: Python 3.9+
- **이메일 서비스**: Gmail API (OAuth 2.0 인증)
- **UI 프레임워크**: Tailwind CSS

### 관련 컴포넌트

- `src/pubmed_subs/services/email_service.py`: EmailService 클래스
- `src/pubmed_subs/templates/index.html`: 메인 폼 템플릿
- `src/pubmed_subs/templates/base.html`: AJAX 유틸리티 (ajaxRequest)
- `src/pubmed_subs/api/routes.py`: API 라우트

### 기존 인프라

- `EmailService.send_articles()` 메서드가 이미 구현되어 있음
- `/search-once` 엔드포인트가 구독 없이 검색 기능 제공
- 폼에 이메일 입력 필드가 이미 존재함

---

## 2. Assumptions (가정)

### 기술적 가정

1. **Gmail API 인증**: OAuth 토큰이 유효하며 이메일 발송 권한이 있음
2. **EmailService 재사용 가능**: 기존 `send_articles()` 메서드가 일회성 발송에도 적합함
3. **AJAX 인프라**: `ajaxRequest()` 유틸리티가 POST 요청을 안정적으로 처리함

### 비즈니스 가정

1. **구독 미생성**: 이메일 발송 시 구독이 생성되지 않음 (일회성 기능)
2. **폼 데이터 활용**: 현재 폼의 이메일 입력값을 그대로 사용함
3. **검색 결과 필수**: 이메일 발송 전 반드시 검색이 수행되어야 함

### 신뢰도 수준

| 가정 | 신뢰도 | 근거 |
|------|--------|------|
| Gmail API 인증 | High | 기존 구독 이메일 발송 기능 동작 확인됨 |
| EmailService 재사용 | High | 메서드 시그니처가 일회성 발송에 적합 |
| 검색 결과 필수 | High | UX 요구사항으로 명확함 |

---

## 3. Requirements (요구사항)

### 3.1 기능적 요구사항 (EARS 형식)

#### REQ-001: 이메일 발송 버튼 표시 (Ubiquitous)

> 시스템은 **항상** "즉시 실행" 버튼 옆에 "이메일 발송" 버튼을 표시해야 한다.

- 버튼은 query-result 섹션 내에 위치함
- "즉시 실행" 버튼과 동일한 행에 배치됨
- 버튼 스타일은 기존 UI 패턴과 일관성 유지

#### REQ-002: 버튼 비활성화 조건 (State-Driven)

> **IF** PubMed 쿼리가 생성되지 않은 상태 **THEN** "이메일 발송" 버튼은 비활성화되어야 한다.

- 쿼리 생성 후 버튼 활성화
- 폼 초기화 시 버튼 비활성화

#### REQ-003: 이메일 입력 검증 (Event-Driven)

> **WHEN** 사용자가 "이메일 발송" 버튼을 클릭 **THEN** 시스템은 이메일 입력값을 검증해야 한다.

- 이메일 필드가 비어있으면 경고 표시
- 유효하지 않은 이메일 형식이면 경고 표시

#### REQ-004: 검색 및 이메일 발송 (Event-Driven)

> **WHEN** 유효한 이메일과 PubMed 쿼리가 있는 상태에서 "이메일 발송" 버튼을 클릭 **THEN** 시스템은 논문을 검색하고 결과를 이메일로 발송해야 한다.

- `/search-once` 방식으로 논문 검색 수행
- 검색 결과를 EmailService를 통해 발송
- 구독은 생성하지 않음

#### REQ-005: 로딩 상태 표시 (State-Driven)

> **IF** 이메일 발송이 진행 중인 상태 **THEN** 버튼은 로딩 상태를 표시하고 중복 클릭을 방지해야 한다.

- 스피너 아이콘 표시
- 진행 상태 메시지 표시 (예: "검색 중...", "이메일 발송 중...")
- 관련 버튼들 비활성화

#### REQ-006: 결과 피드백 (Event-Driven)

> **WHEN** 이메일 발송이 완료되면 **THEN** 시스템은 사용자에게 성공/실패 토스트 메시지를 표시해야 한다.

- 성공: "이메일이 발송되었습니다!" 메시지
- 실패: 오류 원인 메시지

#### REQ-007: 구독 미생성 (Unwanted)

> 시스템은 이메일 발송 시 구독을 **생성하지 않아야 한다**.

- 데이터베이스에 Subscription 레코드 생성 금지
- 일회성 발송 기능으로만 동작

### 3.2 비기능적 요구사항

#### NFR-001: 응답 시간

- 이메일 발송 완료까지 최대 120초 (AI 번역 포함)
- 타임아웃 시 재시도 옵션 제공

#### NFR-002: 에러 처리

- Gmail API 오류 시 사용자 친화적 메시지 표시
- 네트워크 오류 시 재시도 옵션 제공

#### NFR-003: UI 일관성

- 기존 버튼 스타일과 일관된 디자인
- 다크 모드 지원

---

## 4. Specifications (세부 명세)

### 4.1 API 엔드포인트

#### POST /send-email-once

**목적**: 구독 없이 일회성으로 검색 결과를 이메일로 발송

**요청 파라미터**:

| 파라미터 | 타입 | 필수 | 설명 |
|----------|------|------|------|
| email | string | Yes | 수신자 이메일 주소 |
| pubmed_query | string | Yes | PubMed 검색 쿼리 |
| name | string | No | 검색 이름 (이메일 제목에 사용, 기본값: "일회성 검색") |

**응답 스키마**:

```json
{
  "success": boolean,
  "message": string,
  "articles_count": number,
  "articles": [
    {
      "title": string,
      "authors": string,
      "journal": string,
      "url": string,
      "abstract_ko": string
    }
  ]
}
```

**에러 응답**:

| 상태 코드 | 조건 |
|-----------|------|
| 400 | 이메일 또는 쿼리 누락 |
| 404 | 검색 결과 없음 |
| 500 | Gmail API 오류 |
| 408 | 타임아웃 |

### 4.2 프론트엔드 구현

#### 버튼 HTML 구조

```html
<button type="button" id="send-email-btn"
        class="flex-1 py-3 px-4 rounded-xl bg-blue-500 hover:bg-blue-600
               text-white font-semibold shadow-lg shadow-blue-500/30
               hover:shadow-xl transition-all duration-200
               flex items-center justify-center gap-2">
    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
    </svg>
    이메일 발송
</button>
```

#### JavaScript 이벤트 핸들러

- `setLoadingWithProgress()` 함수 사용
- `ajaxRequest()` 유틸리티 사용
- 진행 상태 메시지: "검색 중...", "이메일 발송 중...", "거의 완료되었습니다..."

### 4.3 백엔드 구현

#### 라우트 핸들러 로직

1. 폼 데이터 파싱 (email, pubmed_query, name)
2. 이메일 형식 검증
3. PubMedService로 논문 검색
4. OllamaService로 초록 번역 (기존 로직 재사용)
5. EmailService.send_articles() 호출
6. 결과 반환

### 4.4 EmailService 활용

기존 메서드 시그니처:

```python
async def send_articles(
    self,
    to_email: str,
    subscription_name: str,
    articles: list[Article],
) -> bool
```

- `subscription_name` 파라미터에 "일회성 검색" 또는 사용자 입력 이름 전달
- 반환값으로 성공 여부 확인

---

## 5. Traceability (추적성)

| 요구사항 | 구현 파일 | 테스트 파일 |
|----------|-----------|-------------|
| REQ-001 | templates/index.html | tests/test_routes.py |
| REQ-002 | templates/index.html | tests/test_routes.py |
| REQ-003 | templates/index.html | tests/test_routes.py |
| REQ-004 | api/routes.py | tests/test_routes.py |
| REQ-005 | templates/index.html | tests/test_routes.py |
| REQ-006 | templates/index.html | tests/test_routes.py |
| REQ-007 | api/routes.py | tests/test_routes.py |

---

## 6. 관련 문서

- [SPEC-BUTTON-AJAX-001](../SPEC-BUTTON-AJAX-001/spec.md): AJAX 버튼 패턴
- [SPEC-RUNNOW-FIX-001](../SPEC-RUNNOW-FIX-001/spec.md): 즉시 실행 버튼 구현
- [plan.md](./plan.md): 구현 계획
- [acceptance.md](./acceptance.md): 인수 기준
