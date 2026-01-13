# SPEC-OUTPUT-FORMAT-001: 구현 계획

## 메타데이터

| 필드 | 값 |
|------|-----|
| SPEC ID | SPEC-OUTPUT-FORMAT-001 |
| 문서 유형 | 구현 계획 (Implementation Plan) |
| 관련 SPEC | spec.md |
| 생성일 | 2026-01-14 |
| 담당 | expert-frontend, expert-backend |

---

## 1. 마일스톤 개요

### M1: 출력 형식 개선 (Primary Goal)

**범위:**
- 영어 원문 초록 항상 표시 [REQ-U01, REQ-N02]
- 한글 번역 섹션 분리 표시 [REQ-U03]
- 저널명 스타일링 적용 [REQ-U02]

**수정 대상:**
- `src/pubmed_subs/templates/articles.html`
- `src/pubmed_subs/services/email_service.py`

**우선순위:** High

### M2: HTML 다운로드 기능 (Secondary Goal)

**범위:**
- HTML 다운로드 엔드포인트 추가 [REQ-E02, REQ-E04]
- 다운로드 버튼 UI 추가
- 파일명 형식 적용 [REQ-O01]
- 인쇄용 CSS 포함 [REQ-O02]

**수정 대상:**
- `src/pubmed_subs/api/routes.py`
- `src/pubmed_subs/templates/index.html`

**우선순위:** High

### M3: 이메일 발송 최적화 (Tertiary Goal)

**범위:**
- 검색 결과 세션 저장 [REQ-E01]
- 이메일 발송 시 데이터 재사용 [REQ-E03, REQ-N01]
- 버튼 활성화 조건 처리 [REQ-S03]
- 이메일 형식 동기화 [REQ-O03]

**수정 대상:**
- `src/pubmed_subs/templates/index.html`
- `src/pubmed_subs/api/routes.py`
- `src/pubmed_subs/services/email_service.py`

**우선순위:** Medium

---

## 2. 상세 태스크 분해

### M1: 출력 형식 개선

#### M1-T1: articles.html 템플릿 수정 {#영어초록표시}

**관련 요구사항:** REQ-U01, REQ-N02

**변경 내용:**
1. `<details>` 요소를 일반 `<div>` 요소로 교체
2. 영문 초록 섹션 헤더 추가 ("영문 초록 (Original Abstract)")
3. 한글 요약 섹션 아래에 영문 초록 섹션 배치

**기술적 접근:**
```html
<!-- 변경 전 -->
<details class="group">
    <summary>영문 초록 보기</summary>
    <div>{{ article.abstract_en }}</div>
</details>

<!-- 변경 후 -->
<div class="mt-4 p-4 bg-slate-50 dark:bg-slate-800/50 rounded-xl border border-slate-200 dark:border-slate-700">
    <h4 class="flex items-center gap-2 mb-3 font-semibold text-slate-700 dark:text-slate-300">
        <svg class="w-4 h-4"><!-- 아이콘 --></svg>
        영문 초록 (Original Abstract)
    </h4>
    <p class="text-slate-600 dark:text-slate-400 text-sm leading-relaxed">
        {{ article.abstract_en }}
    </p>
</div>
```

#### M1-T2: 한글 번역 섹션 분리 {#한글섹션분리}

**관련 요구사항:** REQ-U03, REQ-S02

**변경 내용:**
1. 기존 단일 블록을 4개 섹션으로 분리 (요약, 방법, 결과, 결론)
2. 각 섹션에 구분된 스타일 박스 적용
3. 조건부 렌더링으로 내용 있는 섹션만 표시

**데이터 구조 변경:**

현재 `abstract_ko` 필드가 단일 문자열로 저장됨:
```python
abstract_ko = translation.summary
if translation.method:
    abstract_ko += f"\n\n【방법】{translation.method}"
# ...
```

**옵션 A: 프론트엔드 파싱** (권장)
- 기존 데이터 구조 유지
- JavaScript/Jinja2에서 `【방법】`, `【결과】`, `【결론】` 구분자로 파싱
- 하위 호환성 유지

**옵션 B: 백엔드 구조화**
- `abstract_ko`를 JSON 객체로 변경
- DB 스키마 수정 필요
- 마이그레이션 비용 발생

**선택: 옵션 A (프론트엔드 파싱)**

**Jinja2 필터 또는 JavaScript 구현:**
```javascript
function parseKoreanAbstract(abstractKo) {
    const sections = {
        summary: '',
        method: '',
        result: '',
        conclusion: ''
    };

    // 섹션 구분자로 파싱
    const methodMatch = abstractKo.match(/【방법】([\s\S]*?)(?=【|$)/);
    const resultMatch = abstractKo.match(/【결과】([\s\S]*?)(?=【|$)/);
    const conclusionMatch = abstractKo.match(/【결론】([\s\S]*?)(?=【|$)/);

    // 첫 번째 【 전까지가 요약
    const summaryEnd = abstractKo.indexOf('【');
    sections.summary = summaryEnd > 0
        ? abstractKo.substring(0, summaryEnd).trim()
        : abstractKo;

    if (methodMatch) sections.method = methodMatch[1].trim();
    if (resultMatch) sections.result = resultMatch[1].trim();
    if (conclusionMatch) sections.conclusion = conclusionMatch[1].trim();

    return sections;
}
```

#### M1-T3: 저널명 스타일링 {#저널명스타일링}

**관련 요구사항:** REQ-U02

**변경 내용:**
```html
<!-- 변경 전 -->
<span>{{ article.journal }}</span>
<span class="text-slate-400">·</span>
<span>{{ article.pub_date }}</span>

<!-- 변경 후 -->
<span class="font-bold italic text-primary-600 dark:text-primary-400">
    {{ article.journal }}
</span>
<span class="text-slate-400 mx-2">|</span>
<span>{{ article.pub_date }}</span>
```

#### M1-T4: email_service.py 출력 형식 동기화 {#이메일형식동기화}

**관련 요구사항:** REQ-O03

**변경 내용:**
1. `_build_html_email()` 메서드에 개선된 형식 적용
2. 영어 초록 섹션 추가
3. 한글 번역 섹션 분리
4. 저널명 스타일링 적용

---

### M2: HTML 다운로드 기능

#### M2-T1: 다운로드 API 엔드포인트 추가

**관련 요구사항:** REQ-E02, REQ-E04, REQ-N03

**새로운 엔드포인트:**
```python
@router.post("/download-html")
async def download_html(
    articles: list[dict] = Body(...),
    query: str = Body(default="검색결과")
):
    """검색 결과를 HTML 파일로 다운로드"""
```

**응답 형식:**
```python
from fastapi.responses import Response

html_content = generate_download_html(articles, query)
filename = generate_filename(query)

return Response(
    content=html_content,
    media_type="text/html",
    headers={
        "Content-Disposition": f'attachment; filename="{filename}"'
    }
)
```

#### M2-T2: 다운로드 HTML 템플릿 생성

**관련 요구사항:** REQ-E04, REQ-O02

**템플릿 구조:**
```html
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>PubMed 검색 결과</title>
    <style>
        /* 화면용 스타일 */
        body { font-family: 'Malgun Gothic', sans-serif; }
        .article { margin-bottom: 2rem; border: 1px solid #e0e0e0; }
        /* ... */

        /* 인쇄용 스타일 */
        @media print {
            .no-print { display: none; }
            .article { page-break-inside: avoid; }
        }
    </style>
</head>
<body>
    <header>
        <h1>PubMed 검색 결과</h1>
        <p>검색 쿼리: {{ query }}</p>
        <p>생성일시: {{ timestamp }}</p>
    </header>

    {% for article in articles %}
    <article class="article">
        <!-- 개선된 형식 적용 -->
    </article>
    {% endfor %}

    <footer>
        <p>PubMed 자동 검색 시스템에서 생성됨</p>
    </footer>
</body>
</html>
```

#### M2-T3: 다운로드 버튼 UI 추가

**관련 요구사항:** REQ-E02

**위치:** index.html의 모달 내부 또는 즉시 실행 결과 영역

```html
<button type="button" id="download-html-btn"
        class="flex-1 min-w-[140px] py-3 px-4 rounded-xl bg-teal-500 hover:bg-teal-600 text-white font-semibold shadow-lg"
        disabled>
    <svg class="w-5 h-5"><!-- 다운로드 아이콘 --></svg>
    HTML 다운로드
</button>
```

#### M2-T4: 파일명 형식 구현 {#파일명형식}

**관련 요구사항:** REQ-O01

**파일명 생성 함수:**
```python
import re
from datetime import datetime

def generate_filename(query: str) -> str:
    # 쿼리에서 주요 키워드 추출 (영문, 숫자만)
    keywords = re.sub(r'[^a-zA-Z0-9\s]', '', query)
    keywords = '_'.join(keywords.split()[:3])  # 최대 3단어

    # 타임스탬프
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    return f"PubMed_Results_{keywords}_{timestamp}.html"
```

#### M2-T5: 인쇄용 CSS 구현 {#인쇄용CSS}

**관련 요구사항:** REQ-O02

```css
@media print {
    /* 페이지 설정 */
    @page {
        size: A4;
        margin: 2cm;
    }

    /* 불필요 요소 숨김 */
    .no-print, button, nav, footer { display: none !important; }

    /* 페이지 나눔 */
    .article { page-break-inside: avoid; }
    h1, h2, h3 { page-break-after: avoid; }

    /* 인쇄 최적화 */
    body {
        font-size: 10pt;
        line-height: 1.4;
        color: #000;
    }

    a { text-decoration: underline; }
    a::after { content: " (" attr(href) ")"; font-size: 8pt; }
}
```

---

### M3: 이메일 발송 최적화

#### M3-T1: 검색 결과 세션 저장

**관련 요구사항:** REQ-E01

**JavaScript 구현:**
```javascript
let cachedSearchResults = null;

// 즉시 실행 결과 저장
async function runSearch() {
    const response = await fetch('/search-once', { ... });
    const data = await response.json();

    if (data.success && data.articles.length > 0) {
        // 결과 캐싱
        cachedSearchResults = {
            articles: data.articles,
            query: document.getElementById('pubmed_query').value,
            timestamp: new Date().toISOString()
        };

        // sessionStorage 백업 (페이지 새로고침 대비)
        sessionStorage.setItem('searchResults', JSON.stringify(cachedSearchResults));

        // 다운로드 및 이메일 버튼 활성화
        enableActionButtons();
    }
}
```

#### M3-T2: 이메일 발송 데이터 재사용

**관련 요구사항:** REQ-E03, REQ-N01

**새로운 API 엔드포인트 또는 기존 엔드포인트 수정:**

**옵션 A: 새 엔드포인트** (권장)
```python
@router.post("/send-email-cached")
async def send_email_cached(
    articles: list[dict] = Body(...),
    email: str = Body(...),
):
    """캐시된 검색 결과로 이메일 발송 (API 호출 없음)"""
```

**옵션 B: 기존 엔드포인트 수정**
- `/send-email-once`에 `articles` 파라미터 추가
- 파라미터가 있으면 재사용, 없으면 기존 로직 실행

**JavaScript 클라이언트:**
```javascript
async function sendEmailWithCachedData() {
    if (!cachedSearchResults) {
        showToast('먼저 즉시 실행을 수행해주세요.', 'warning');
        return;
    }

    const response = await fetch('/send-email-cached', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            articles: cachedSearchResults.articles,
            email: document.getElementById('email').value
        })
    });
    // ...
}
```

#### M3-T3: 버튼 활성화 조건 처리

**관련 요구사항:** REQ-S03

```javascript
function enableActionButtons() {
    document.getElementById('download-html-btn').disabled = false;
    document.getElementById('send-email-btn').disabled = false;
}

function disableActionButtons() {
    document.getElementById('download-html-btn').disabled = true;
    document.getElementById('send-email-btn').disabled = true;
}

// 페이지 로드 시 sessionStorage 확인
document.addEventListener('DOMContentLoaded', () => {
    const stored = sessionStorage.getItem('searchResults');
    if (stored) {
        cachedSearchResults = JSON.parse(stored);
        enableActionButtons();
    } else {
        disableActionButtons();
    }
});
```

---

## 3. 의존성

```
M1-T1 (articles.html 수정)
    └── 의존성 없음 (독립 태스크)

M1-T2 (한글 섹션 분리)
    └── 의존성 없음 (독립 태스크)

M1-T3 (저널명 스타일링)
    └── 의존성 없음 (독립 태스크)

M1-T4 (email_service.py 동기화)
    └── M1-T1, M1-T2, M1-T3 완료 후 (형식 확정 필요)

M2-T1 (API 엔드포인트)
    └── 의존성 없음 (독립 태스크)

M2-T2 (다운로드 템플릿)
    ├── M1-T1, M1-T2, M1-T3 (형식 참조)
    └── M2-T1 (엔드포인트 사용)

M2-T3 (다운로드 버튼)
    └── M2-T1 (엔드포인트 필요)

M3-T1 (세션 저장)
    └── 의존성 없음 (독립 태스크)

M3-T2 (이메일 재사용)
    └── M3-T1 (캐시 데이터 필요)

M3-T3 (버튼 활성화)
    └── M3-T1 (상태 확인 필요)
```

---

## 4. 위험 분석

### 위험 1: JavaScript 변수 데이터 손실

**영향:** 페이지 새로고침 시 검색 결과 소실
**완화:** sessionStorage에 백업 저장
**우선순위:** Medium

### 위험 2: 한글 번역 파싱 오류

**영향:** 섹션 구분 실패로 단일 블록 표시
**완화:** 폴백 로직으로 전체 내용을 요약에 표시
**우선순위:** Low

### 위험 3: 대용량 HTML 파일 생성 지연

**영향:** 다운로드 타임아웃
**완화:** 논문 개수 제한 (최대 20개)
**우선순위:** Medium

### 위험 4: 이메일 데이터 불일치

**영향:** 캐시된 데이터와 이메일 내용 차이
**완화:** 데이터 직렬화/역직렬화 검증 테스트
**우선순위:** Low

---

## 5. 기술적 고려사항

### 5.1 보안

- HTML 다운로드 시 XSS 방지를 위한 escape 처리
- 이메일 주소 검증 강화

### 5.2 성능

- 다운로드 HTML 생성은 서버사이드 렌더링
- 대용량 결과 시 스트리밍 응답 고려

### 5.3 테스트

- 각 마일스톤별 단위 테스트 작성
- E2E 테스트로 전체 플로우 검증
- 다양한 한글 번역 형식에 대한 파싱 테스트

---

## 6. 추적성 태그

```
[SPEC-OUTPUT-FORMAT-001/plan.md]
├── M1-T1 → [REQ-U01, REQ-N02]
├── M1-T2 → [REQ-U03, REQ-S02]
├── M1-T3 → [REQ-U02]
├── M1-T4 → [REQ-O03]
├── M2-T1 → [REQ-E02, REQ-E04, REQ-N03]
├── M2-T2 → [REQ-E04, REQ-O02]
├── M2-T3 → [REQ-E02]
├── M2-T4 → [REQ-O01]
├── M2-T5 → [REQ-O02]
├── M3-T1 → [REQ-E01]
├── M3-T2 → [REQ-E03, REQ-N01]
└── M3-T3 → [REQ-S03]
```
