# SPEC-RUNNOW-FIX-001: "즉시 실행" 버튼 오류 수정

## 메타데이터

| 항목 | 값 |
|------|------|
| SPEC ID | SPEC-RUNNOW-FIX-001 |
| 제목 | "즉시 실행" 버튼 JSON 파싱 오류 및 동작 수정 |
| 생성일 | 2026-01-13 |
| 상태 | Planned |
| 우선순위 | High |
| 담당 에이전트 | expert-backend, expert-frontend |

---

## 환경 (Environment)

### 현재 시스템 구성

- **프레임워크**: FastAPI (Python 백엔드)
- **템플릿 엔진**: Jinja2
- **프론트엔드**: Vanilla JavaScript + Tailwind CSS
- **AJAX 라이브러리**: 자체 구현 (`ajaxRequest()` 함수)

### 관련 파일

| 파일 경로 | 역할 |
|-----------|------|
| `src/pubmed_subs/templates/base.html` | AJAX 유틸리티 함수 정의 |
| `src/pubmed_subs/templates/index.html` | 메인 UI 및 버튼 이벤트 핸들러 |
| `src/pubmed_subs/api/routes.py` | API 엔드포인트 정의 |

---

## 가정 (Assumptions)

### 비즈니스 가정

- **A-001**: 사용자는 "즉시 실행" 버튼을 클릭할 때 구독 생성 없이 검색 결과만 확인하기를 원한다
- **A-002**: "구독하기" 버튼만 새로운 구독을 생성해야 한다
- **A-003**: "즉시 실행" 결과는 데이터베이스에 저장되지 않아야 한다

### 기술 가정

- **A-004**: 백엔드는 `Accept: application/json` 헤더가 없으면 HTML 리다이렉트를 반환한다
- **A-005**: FormData 전송 시에도 JSON 응답을 받으려면 Accept 헤더가 필수이다
- **A-006**: 기존 `/run-now/{subscription_id}` 엔드포인트는 이미 저장된 구독에 대해서만 동작한다

---

## 요구사항 (Requirements)

### FR-001: ajaxRequest Accept 헤더 수정

**유형**: Event-Driven (이벤트 기반)

**EARS 형식**:
> **WHEN** `ajaxRequest()` 함수가 서버로 요청을 전송할 때
> **THEN** 시스템은 **항상** `Accept: application/json` 헤더를 포함해야 한다

**근거**:
- 현재 `ajaxRequest()` 함수는 FormData 전송 시 Accept 헤더를 설정하지 않음
- 백엔드의 `wants_json_response()` 함수가 Accept 헤더를 확인하여 응답 형식 결정
- Accept 헤더 누락 시 HTML 리다이렉트 응답이 반환되어 JSON 파싱 오류 발생

**영향받는 파일**: `src/pubmed_subs/templates/base.html`

---

### FR-002: 일회성 검색 엔드포인트 생성

**유형**: Event-Driven (이벤트 기반)

**EARS 형식**:
> **WHEN** 클라이언트가 `POST /search-once` 엔드포인트에 `pubmed_query`를 전송할 때
> **THEN** 시스템은 PubMed 검색을 수행하고 결과를 JSON으로 반환해야 한다
> **AND** 시스템은 데이터베이스에 구독이나 논문을 저장**하지 않아야 한다**

**입력 파라미터**:
| 파라미터 | 타입 | 필수 | 설명 |
|----------|------|------|------|
| `pubmed_query` | string | Yes | PubMed 검색 쿼리 |
| `max_results` | int | No | 최대 결과 수 (기본값: 10) |

**응답 형식**:
```json
{
    "success": true,
    "count": 5,
    "articles": [
        {
            "pmid": "12345678",
            "title": "논문 제목",
            "authors": "저자 목록",
            "journal": "저널명",
            "pub_date": "2024-01-01",
            "abstract": "초록 내용",
            "url": "https://pubmed.ncbi.nlm.nih.gov/12345678/"
        }
    ]
}
```

**영향받는 파일**: `src/pubmed_subs/api/routes.py`

---

### FR-003: "즉시 실행" 버튼 핸들러 수정

**유형**: Event-Driven (이벤트 기반)

**EARS 형식**:
> **WHEN** 사용자가 폼의 "즉시 실행" 버튼을 클릭할 때
> **THEN** 시스템은 `/search-once` 엔드포인트를 호출해야 한다
> **AND** 시스템은 검색 결과를 모달 창에 표시해야 한다
> **AND** 시스템은 구독 목록에 새 항목을 추가**하지 않아야 한다**

**현재 동작 (문제)**:
- "즉시 실행" 버튼이 `/subscribe` 엔드포인트 호출
- 구독이 생성되고 페이지가 리로드됨

**기대 동작 (수정 후)**:
- "즉시 실행" 버튼이 `/search-once` 엔드포인트 호출
- 검색 결과가 모달에 표시됨
- 페이지 리로드 없음, 구독 생성 없음

**영향받는 파일**: `src/pubmed_subs/templates/index.html`

---

### NFR-001: 에러 처리

**유형**: Unwanted (금지 동작)

**EARS 형식**:
> 시스템은 JSON 파싱 오류 메시지를 사용자에게 직접 노출**하지 않아야 한다**

**상세 설명**:
- "Unexpected token '<'" 같은 기술적 오류 메시지 대신 사용자 친화적 메시지 표시
- 네트워크 오류, 타임아웃 등에 대해 적절한 한국어 메시지 제공

---

### NFR-002: 응답 시간

**유형**: State-Driven (상태 기반)

**EARS 형식**:
> **IF** `/search-once` 요청이 10건 이하의 논문을 조회한다면
> **THEN** 응답 시간은 5초 이내여야 한다

---

## 명세 (Specifications)

### 기술 명세

#### ajaxRequest 함수 수정

**변경 위치**: `base.html` 라인 320-334

**현재 코드**:
```javascript
const fetchOptions = {
    method,
    signal: controller.signal,
    headers: { ...headers }
};

if (body) {
    if (body instanceof FormData) {
        fetchOptions.body = body;
    } else {
        fetchOptions.headers['Content-Type'] = 'application/json';
        fetchOptions.body = JSON.stringify(body);
    }
}
```

**수정 방향**:
```javascript
const fetchOptions = {
    method,
    signal: controller.signal,
    headers: {
        'Accept': 'application/json',  // 추가
        ...headers
    }
};
```

---

#### /search-once 엔드포인트 추가

**HTTP 메서드**: POST
**경로**: `/search-once`
**Content-Type**: `application/x-www-form-urlencoded` 또는 `multipart/form-data`

**처리 로직**:
1. `pubmed_query` 파라미터 유효성 검증
2. PubMed API 검색 수행 (기존 `pubmed_service.search()` 활용)
3. 논문 상세 정보 조회 (기존 `pubmed_service.fetch_articles()` 활용)
4. JSON 응답 반환 (데이터베이스 저장 없음)

---

#### run-now-btn 이벤트 핸들러 수정

**변경 위치**: `index.html` 라인 402-459

**현재 로직**:
1. FormData 생성 (전체 폼 데이터)
2. `/subscribe` POST 요청
3. 성공 시 페이지 리로드

**수정 로직**:
1. `pubmed_query` 값만 추출
2. `/search-once` POST 요청
3. 성공 시 모달에 결과 표시

---

## 추적성 (Traceability)

### 태그

```
[SPEC-RUNNOW-FIX-001]
[FR-001][FR-002][FR-003]
[NFR-001][NFR-002]
```

### 관련 SPEC

| SPEC ID | 관계 | 설명 |
|---------|------|------|
| SPEC-BUTTON-AJAX-001 | 선행 | AJAX 버튼 로딩 상태 개선 (완료) |
| SPEC-BUTTON-FORM-001 | 선행 | Form 버튼 AJAX 변환 (완료) |

---

## 변경 이력

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0 | 2026-01-13 | workflow-spec | 초기 SPEC 작성 |
