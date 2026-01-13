# SPEC-OUTPUT-FORMAT-001: 논문 결과 출력 형식 개선

## 메타데이터

| 필드 | 값 |
|------|-----|
| SPEC ID | SPEC-OUTPUT-FORMAT-001 |
| 제목 | 논문 결과 출력 형식 개선 및 HTML 다운로드 기능 추가 |
| 상태 | Planned |
| 우선순위 | High |
| 생성일 | 2026-01-14 |
| 수정일 | 2026-01-14 |
| 담당 | expert-frontend, expert-backend |
| 관련 파일 | articles.html, email_service.py, routes.py, index.html |

---

## HISTORY

| 버전 | 날짜 | 변경 내용 | 작성자 |
|------|------|----------|--------|
| 1.0.0 | 2026-01-14 | 최초 작성 | walehn |

---

## 1. 배경 및 목적

### 1.1 현재 상태

현재 PubmedSubs의 논문 결과 출력에는 다음과 같은 제한사항이 있습니다:

- **영어 초록**: `<details>` 요소로 접혀있어 펼쳐야 볼 수 있음
- **한글 번역**: 방법/결과/결론이 단일 블록으로 표시됨
- **저널명**: 단순 텍스트로 표시 (스타일링 없음)
- **HTML 다운로드**: 기능 없음 (이메일 발송만 가능)
- **이메일 발송**: 즉시 실행 후 이메일 발송 시 중복 API 호출 발생

### 1.2 목표 상태

- **영어 초록**: 항상 펼쳐진 상태로 표시
- **한글 번역**: 방법/결과/결론을 별도 박스로 시각적 분리
- **저널명**: Bold + Italic 스타일 + 출판일 구분자 적용 (예: ***Radiology*** | 2026-01-14)
- **HTML 다운로드**: 즉시 실행 결과를 HTML 파일로 다운로드 가능
- **이메일 발송**: 즉시 실행 결과 데이터 재사용으로 중복 호출 방지

### 1.3 참조 파일

- `PubMed_Results_LLM_AI_hkkim_20260108.html` - 목표 출력 형식의 레퍼런스

---

## 2. EARS 요구사항

### 2.1 유비쿼터스 요구사항 (Ubiquitous)

- [REQ-U01] 시스템은 **항상** 논문 결과 표시 시 영어 원문 초록을 펼쳐진 상태로 보여주어야 한다
- [REQ-U02] 시스템은 **항상** 저널명을 Bold Italic 스타일로 표시하고 출판일과 구분자(|)로 분리하여 보여주어야 한다
- [REQ-U03] 시스템은 **항상** 한글 번역 섹션에서 방법(Method), 결과(Result), 결론(Conclusion)을 시각적으로 구분된 박스로 표시해야 한다

### 2.2 이벤트 기반 요구사항 (Event-Driven)

- [REQ-E01] **WHEN** 사용자가 즉시 실행 버튼을 클릭하면 **THEN** 검색 결과를 화면에 표시하고 결과 데이터를 세션에 임시 저장한다
- [REQ-E02] **WHEN** 사용자가 HTML 다운로드 버튼을 클릭하면 **THEN** 현재 표시된 검색 결과를 HTML 파일로 다운로드한다
- [REQ-E03] **WHEN** 사용자가 이메일 발송 버튼을 클릭하면 **THEN** 세션에 저장된 결과 데이터를 재사용하여 이메일을 발송한다
- [REQ-E04] **WHEN** HTML 다운로드가 요청되면 **THEN** 개선된 출력 형식(영어 초록 포함, 섹션 분리, 저널 스타일링)이 적용된 HTML 파일을 생성한다

### 2.3 상태 기반 요구사항 (State-Driven)

- [REQ-S01] **IF** 즉시 실행 결과가 세션에 존재하면 **THEN** HTML 다운로드 및 이메일 발송 시 해당 데이터를 재사용한다
- [REQ-S02] **IF** 한글 번역에 방법/결과/결론 섹션이 없으면 **THEN** 해당 섹션 박스는 표시하지 않는다
- [REQ-S03] **IF** 세션에 검색 결과가 없으면 **THEN** HTML 다운로드 및 이메일 발송 버튼을 비활성화한다

### 2.4 금지 요구사항 (Unwanted)

- [REQ-N01] 시스템은 이메일 발송 시 이미 검색된 결과가 있으면 **중복 API 호출을 하지 않아야 한다**
- [REQ-N02] 시스템은 영어 초록을 접힌 상태(details 요소)로 **표시하지 않아야 한다**
- [REQ-N03] 시스템은 HTML 다운로드 시 원본 API 응답을 그대로 **출력하지 않아야 한다** (가공된 형식 적용 필수)

### 2.5 선택적 요구사항 (Optional)

- [REQ-O01] **가능하면** HTML 다운로드 파일명에 날짜와 검색 쿼리를 포함하여 구분하기 쉽게 한다
- [REQ-O02] **가능하면** 다운로드된 HTML에 인쇄용 CSS 스타일을 포함한다
- [REQ-O03] **가능하면** 이메일 본문에도 개선된 출력 형식을 동일하게 적용한다

---

## 3. 변경 범위

### 3.1 수정 대상 파일

| 파일 경로 | 변경 유형 | 설명 |
|-----------|-----------|------|
| `src/pubmed_subs/templates/articles.html` | 수정 | 영어 초록 항상 표시, 한글 섹션 분리, 저널명 스타일링 |
| `src/pubmed_subs/services/email_service.py` | 수정 | 이메일 본문에 개선된 출력 형식 적용 |
| `src/pubmed_subs/api/routes.py` | 수정 | 검색 결과 재사용 로직, HTML 다운로드 엔드포인트 추가 |
| `src/pubmed_subs/templates/index.html` | 수정 | HTML 다운로드 버튼 추가, 결과 데이터 임시 저장 로직 |

### 3.2 신규 생성 파일 (선택)

| 파일 경로 | 설명 |
|-----------|------|
| `src/pubmed_subs/templates/download_template.html` | HTML 다운로드용 독립 템플릿 (선택) |

---

## 4. 요구사항 상세

### 4.1 영어 원문 초록 표시 (REQ-U01)

**현재 구현:**
```html
<details class="group">
    <summary>영문 초록 보기</summary>
    <div>{{ article.abstract_en }}</div>
</details>
```

**목표 구현:**
```html
<div class="abstract-en-section">
    <h4>영문 초록 (Original Abstract)</h4>
    <p>{{ article.abstract_en }}</p>
</div>
```

### 4.2 한글 번역 섹션 분리 (REQ-U03)

**현재 구현:**
```
전체 요약
【방법】...
【결과】...
【결론】...
```

**목표 구현:**
```
┌─────────────────────────────────┐
│ 요약 (Summary)                  │
│ [요약 내용]                     │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│ 방법 (Method)                   │
│ [방법 내용]                     │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│ 결과 (Result)                   │
│ [결과 내용]                     │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│ 결론 (Conclusion)               │
│ [결론 내용]                     │
└─────────────────────────────────┘
```

### 4.3 저널명 스타일링 (REQ-U02)

**현재 구현:**
```html
<span>{{ article.journal }}</span>
<span class="text-slate-400">·</span>
<span>{{ article.pub_date }}</span>
```

**목표 구현:**
```html
<span class="font-bold italic">{{ article.journal }}</span>
<span class="text-slate-400 mx-2">|</span>
<span>{{ article.pub_date }}</span>
```

### 4.4 HTML 다운로드 기능 (REQ-E02, REQ-E04)

**새로운 API 엔드포인트:**
- `POST /download-html` - 검색 결과를 HTML 파일로 다운로드
- 요청: `articles` (JSON 배열)
- 응답: `Content-Type: text/html`, `Content-Disposition: attachment`

**다운로드 파일명 형식:**
```
PubMed_Results_{쿼리요약}_{날짜시간}.html
예: PubMed_Results_AI_Radiology_20260114_153045.html
```

### 4.5 이메일 발송 최적화 (REQ-E03, REQ-N01)

**현재 흐름:**
1. 즉시 실행 → PubMed API 호출 → AI 번역 → 화면 표시
2. 이메일 발송 → PubMed API 재호출 → AI 번역 재실행 → 이메일 발송

**개선 흐름:**
1. 즉시 실행 → PubMed API 호출 → AI 번역 → 화면 표시 + JavaScript 변수에 저장
2. 이메일 발송 → JavaScript 변수에서 데이터 전달 → 이메일 발송 (API 호출 없음)

---

## 5. 제약사항

### 5.1 기술적 제약

- Jinja2 템플릿 엔진 사용 유지
- FastAPI 비동기 패턴 준수
- 기존 Tailwind CSS 클래스 스타일 유지

### 5.2 운영 제약

- 다운로드 HTML 파일 크기 5MB 이하 유지
- 브라우저 호환성: Chrome, Firefox, Safari, Edge 최신 버전

### 5.3 하위 호환성

- 기존 `/search-once`, `/send-email-once` 엔드포인트 동작 유지
- 기존 구독 기반 이메일 발송 로직 영향 없음

---

## 6. 성공 기준

1. **기능 동작**: 모든 5개 요구사항 정상 구현
2. **시각적 일관성**: 참조 파일(PubMed_Results_LLM_AI_hkkim_20260108.html)과 유사한 출력 형식
3. **성능**: 이메일 발송 시 API 중복 호출 제거로 응답 시간 50% 이상 단축
4. **사용성**: HTML 다운로드 버튼 클릭 시 3초 이내 파일 다운로드 시작
5. **테스트 커버리지**: 새로운 기능에 대해 85% 이상 유지

---

## 7. 위험 요소

| 위험 | 영향도 | 발생 가능성 | 완화 방안 |
|------|--------|-------------|-----------|
| JavaScript 변수 데이터 손실 | Medium | Low | sessionStorage 백업 저장 |
| 대용량 검색 결과 HTML 생성 지연 | Medium | Medium | 결과 개수 제한 (최대 20개) |
| 기존 템플릿 스타일 충돌 | Low | Low | 새 CSS 클래스로 분리 |
| 이메일 발송 데이터 불일치 | Medium | Low | 데이터 직렬화/역직렬화 검증 |

---

## 8. 추적성 태그

```
[SPEC-OUTPUT-FORMAT-001]
├── [REQ-U01] → plan.md#영어초록표시
├── [REQ-U02] → plan.md#저널명스타일링
├── [REQ-U03] → plan.md#한글섹션분리
├── [REQ-E01] → acceptance.md#즉시실행-결과저장
├── [REQ-E02] → acceptance.md#HTML다운로드
├── [REQ-E03] → acceptance.md#이메일재사용
├── [REQ-E04] → acceptance.md#HTML형식생성
├── [REQ-S01] → acceptance.md#세션데이터재사용
├── [REQ-S02] → acceptance.md#조건부섹션표시
├── [REQ-S03] → acceptance.md#버튼활성화조건
├── [REQ-N01] → acceptance.md#중복호출방지
├── [REQ-N02] → plan.md#초록항상표시
├── [REQ-N03] → acceptance.md#HTML가공
├── [REQ-O01] → plan.md#파일명형식
├── [REQ-O02] → plan.md#인쇄용CSS
└── [REQ-O03] → plan.md#이메일형식동기화
```
