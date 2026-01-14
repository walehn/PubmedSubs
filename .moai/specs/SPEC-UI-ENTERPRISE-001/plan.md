# SPEC-UI-ENTERPRISE-001: 구현 계획

## TAG 블록

```yaml
spec_id: SPEC-UI-ENTERPRISE-001
document_type: plan
version: 1.1.0
status: Completed
completed: 2026-01-14
```

---

## 1. 개요

### 1.1 목적

PubmedSubs 프론트엔드를 전문적인 엔터프라이즈 수준의 UI/UX로 개편하여 사용자 경험을 향상시킨다.

### 1.2 범위

| 포함 | 제외 |
|------|------|
| 메인 페이지 레이아웃 개선 | 백엔드 로직 변경 |
| 논문 목록 페이지 개선 | API 엔드포인트 변경 |
| 폼 컴포넌트 스타일링 | 새로운 기능 추가 |
| 모달/다이얼로그 개선 | JavaScript 프레임워크 도입 |
| 용어 및 톤앤매너 개선 | 데이터베이스 스키마 변경 |

### 1.3 기술적 접근법

1. **점진적 개선**: 기존 코드베이스를 유지하며 단계적으로 스타일 개선
2. **컴포넌트 기반 사고**: 재사용 가능한 CSS 클래스와 패턴 정의
3. **다크 모드 우선**: 모든 스타일에 다크 모드 대응 포함
4. **모바일 우선**: 반응형 디자인 원칙 적용

---

## 2. 마일스톤 구조

### 2.1 마일스톤 개요

```
M1: 기반 시스템 개선 (Primary Goal)
    ├── base.html 리팩토링
    ├── CSS 변수 및 공통 클래스 정의
    └── 색상 팔레트 정제

M2: 메인 페이지 개편 (Primary Goal)
    ├── 헤더 영역 개선
    ├── 구독 폼 영역 개선
    └── 구독 목록 영역 개선

M3: 폼/버튼 컴포넌트 개선 (Secondary Goal)
    ├── 입력 필드 스타일링
    ├── 버튼 계층 구조 정립
    └── 검증 피드백 개선

M4: 모달/다이얼로그 개선 (Secondary Goal)
    ├── 결과 모달 구조화
    ├── 확인 다이얼로그 개선
    └── 토스트 알림 개선

M5: 논문 목록 페이지 개편 (Secondary Goal)
    ├── 논문 카드 스타일링
    ├── 초록 섹션 분리
    └── 메타데이터 표시 개선

M6: 용어 및 마무리 (Final Goal)
    ├── 용어 표준화 적용
    ├── 톤앤매너 개선
    └── 최종 검토 및 테스트
```

---

## 3. 마일스톤 상세

### M1: 기반 시스템 개선 (Primary Goal)

#### 작업 목록

| ID | 작업 | 파일 | 의존성 |
|----|------|------|--------|
| M1-01 | CSS 변수 정의 (색상, 간격, 그림자) | base.html | 없음 |
| M1-02 | 공통 컴포넌트 클래스 정의 | base.html | M1-01 |
| M1-03 | 타이포그래피 스케일 정리 | base.html | M1-01 |
| M1-04 | 그림자 및 테두리 반경 통일 | base.html | M1-01 |
| M1-05 | 다크 모드 색상 변수 완성 | base.html | M1-01 |

#### 기술 상세

**M1-01: CSS 변수 정의**

```html
<style>
  :root {
    /* Primary Colors */
    --color-primary-50: #eff6ff;
    --color-primary-500: #3b82f6;
    --color-primary-600: #2563eb;
    --color-primary-700: #1d4ed8;

    /* Semantic Colors */
    --color-success: #10b981;
    --color-warning: #f59e0b;
    --color-error: #ef4444;

    /* Surface Colors */
    --color-surface: #ffffff;
    --color-surface-elevated: rgba(255, 255, 255, 0.8);
    --color-border: #e2e8f0;

    /* Spacing Scale */
    --space-1: 0.25rem;
    --space-2: 0.5rem;
    --space-3: 0.75rem;
    --space-4: 1rem;
    --space-6: 1.5rem;
    --space-8: 2rem;

    /* Shadow Scale */
    --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
    --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1);
    --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1);
    --shadow-glow-primary: 0 4px 14px -3px rgb(59 130 246 / 0.4);

    /* Border Radius */
    --radius-md: 0.5rem;
    --radius-lg: 0.75rem;
    --radius-xl: 1rem;
    --radius-2xl: 1.5rem;
    --radius-full: 9999px;
  }

  .dark {
    --color-surface: #1e293b;
    --color-surface-elevated: rgba(30, 41, 59, 0.9);
    --color-border: #334155;
  }
</style>
```

**M1-02: 공통 컴포넌트 클래스**

```css
/* 유리질감 카드 */
.card-glass {
  @apply bg-white/70 dark:bg-slate-800/70
         backdrop-blur-xl border border-slate-200/50 dark:border-slate-700/50
         rounded-2xl shadow-lg;
}

/* 표면 카드 */
.card-surface {
  @apply bg-white dark:bg-slate-800
         border border-slate-200 dark:border-slate-700
         rounded-xl shadow-sm;
}

/* 상승 카드 */
.card-elevated {
  @apply bg-white dark:bg-slate-800
         rounded-xl shadow-lg
         hover:shadow-xl hover:-translate-y-0.5
         transition-all duration-200;
}
```

---

### M2: 메인 페이지 개편 (Primary Goal)

#### 작업 목록

| ID | 작업 | 파일 | 의존성 |
|----|------|------|--------|
| M2-01 | 헤더 브랜딩 개선 | base.html | M1-02 |
| M2-02 | 구독 폼 카드 스타일 개선 | index.html | M1-02 |
| M2-03 | 구독 폼 필드 레이아웃 개선 | index.html | M3-01 |
| M2-04 | 구독 목록 헤더 개선 | index.html | M1-02 |
| M2-05 | 구독 카드 레이아웃 개선 | index.html | M1-02 |
| M2-06 | 빈 상태 디자인 개선 | index.html | M1-02 |
| M2-07 | Footer 영역 전문화 | base.html | M1-02 |

#### 기술 상세

**M2-01: 헤더 브랜딩 개선**

```html
<header class="relative overflow-hidden bg-gradient-to-r from-slate-900 via-primary-900 to-slate-900">
  <!-- 배경 패턴 -->
  <div class="absolute inset-0 opacity-30">
    <div class="absolute inset-0 bg-[url('data:image/svg+xml,...')] bg-repeat"></div>
  </div>

  <!-- 컨텐츠 -->
  <div class="relative z-10 max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <div class="flex items-center gap-4">
      <div class="p-3 bg-white/10 rounded-2xl backdrop-blur-sm ring-1 ring-white/20">
        <!-- Scholar 아이콘 -->
        <svg class="w-8 h-8 text-white">...</svg>
      </div>
      <div>
        <h1 class="text-2xl sm:text-3xl font-bold text-white tracking-tight">
          PubMed Scholar Alert
        </h1>
        <p class="text-white/70 text-sm sm:text-base mt-1">
          의료 연구자를 위한 지능형 학술 논문 모니터링
        </p>
      </div>
    </div>
  </div>
</header>
```

**M2-05: 구독 카드 개선**

```html
<div class="group card-elevated p-5 hover:border-primary-300 dark:hover:border-primary-600">
  <!-- 상태 배지 + 드롭다운 -->
  <div class="flex items-start justify-between mb-4">
    <span class="status-badge status-active">
      <span class="status-dot"></span>
      활성
    </span>
    <button class="actions-menu-btn">
      <svg>...</svg>
    </button>
  </div>

  <!-- 카드 본문 -->
  <h3 class="text-lg font-semibold text-slate-800 dark:text-slate-100 mb-2">
    {{ sub.name }}
  </h3>

  <!-- 메타 정보 -->
  <dl class="space-y-2 text-sm">
    <div class="flex items-center gap-2 text-slate-600 dark:text-slate-400">
      <dt class="sr-only">이메일</dt>
      <svg class="w-4 h-4 text-slate-400">...</svg>
      <dd>{{ sub.email }}</dd>
    </div>
    <div class="flex items-start gap-2 text-slate-600 dark:text-slate-400">
      <dt class="sr-only">검색 조건</dt>
      <svg class="w-4 h-4 text-slate-400 mt-0.5">...</svg>
      <dd class="line-clamp-2">{{ sub.natural_query }}</dd>
    </div>
  </dl>

  <!-- 액션 바 -->
  <div class="flex items-center gap-2 mt-4 pt-4 border-t border-slate-200/50 dark:border-slate-700/50">
    <a href="/articles/{{ sub.id }}" class="btn btn-tertiary btn-sm">
      <svg>...</svg>
      수집된 논문
    </a>
    <button class="btn btn-secondary btn-sm run-subscription" data-id="{{ sub.id }}">
      <svg>...</svg>
      지금 검색
    </button>
  </div>
</div>
```

**M2-07: Footer 영역 전문화**

```html
<footer class="bg-slate-50 dark:bg-slate-900 border-t border-slate-200 dark:border-slate-800">
  <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
    <div class="flex flex-col sm:flex-row justify-between items-center gap-4">
      <!-- 저작권 및 릴리즈 정보 -->
      <div class="text-sm text-slate-600 dark:text-slate-400">
        <p>&copy; {{ release_date }} PubMed Scholar Alert</p>
        <p class="text-xs mt-1">Last release: {{ release_date }}</p>
      </div>

      <!-- 저자 정보 -->
      <div class="text-sm text-slate-500 dark:text-slate-500 text-center sm:text-right">
        <p class="font-medium">Powered by Claude Code</p>
        <p class="text-xs mt-1">
          Created by <span class="font-medium">Hokun Kim, M.D.</span>
        </p>
        <p class="text-xs text-slate-400 dark:text-slate-600">
          Department of Radiology, Seoul St. Mary's Hospital<br>
          College of Medicine, The Catholic University of Korea
        </p>
      </div>
    </div>
  </div>
</footer>
```

**릴리즈 날짜 동적 로딩 구현**:
- `config.py`에서 `pyproject.toml` 버전 정보 로드
- Jinja2 템플릿 컨텍스트에 `release_date` 변수 전달
- 또는 git tag 날짜 사용

---

### M3: 폼/버튼 컴포넌트 개선 (Secondary Goal)

#### 작업 목록

| ID | 작업 | 파일 | 의존성 |
|----|------|------|--------|
| M3-01 | 입력 필드 컴포넌트 클래스 정의 | base.html | M1-01 |
| M3-02 | 버튼 계층 구조 클래스 정의 | base.html | M1-01 |
| M3-03 | 폼 레이블 스타일 개선 | index.html | M3-01 |
| M3-04 | 필드 검증 상태 스타일 | base.html | M3-01 |
| M3-05 | 로딩 상태 스피너 개선 | base.html | M3-02 |

#### 기술 상세

**M3-01: 입력 필드 컴포넌트**

```css
/* 기본 입력 필드 */
.input {
  @apply w-full px-4 py-3 rounded-xl
         border-2 border-slate-200 dark:border-slate-600
         bg-white/80 dark:bg-slate-800/80
         text-slate-900 dark:text-slate-100
         placeholder:text-slate-400 dark:placeholder:text-slate-500
         focus:border-primary-500 dark:focus:border-primary-400
         focus:ring-4 focus:ring-primary-500/20
         outline-none transition-all duration-200;
}

/* 레이블 */
.label {
  @apply block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2;
}

.label-required::after {
  @apply text-red-500 ml-0.5;
  content: '*';
}

/* 도움말 텍스트 */
.input-help {
  @apply text-xs text-slate-500 dark:text-slate-400 mt-1.5;
}

/* 오류 상태 */
.input-error {
  @apply border-red-500 dark:border-red-400
         focus:border-red-500 focus:ring-red-500/20;
}

.input-error-message {
  @apply text-xs text-red-500 dark:text-red-400 mt-1.5
         flex items-center gap-1;
}
```

**M3-02: 버튼 계층 구조**

```css
/* 기본 버튼 */
.btn {
  @apply inline-flex items-center justify-center gap-2
         font-semibold rounded-xl
         transition-all duration-200
         focus:outline-none focus:ring-4;
}

/* 크기 변형 */
.btn-sm { @apply py-1.5 px-3 text-sm; }
.btn-md { @apply py-2.5 px-4 text-base; }
.btn-lg { @apply py-3.5 px-6 text-lg; }

/* Primary 버튼 */
.btn-primary {
  @apply bg-gradient-to-r from-primary-500 to-primary-600
         hover:from-primary-600 hover:to-primary-700
         text-white shadow-lg shadow-primary-500/30
         hover:shadow-xl hover:-translate-y-0.5
         focus:ring-primary-500/50;
}

/* Secondary 버튼 */
.btn-secondary {
  @apply bg-slate-100 dark:bg-slate-700
         text-slate-700 dark:text-slate-200
         hover:bg-slate-200 dark:hover:bg-slate-600
         focus:ring-slate-500/30;
}

/* Tertiary 버튼 */
.btn-tertiary {
  @apply bg-transparent
         text-slate-600 dark:text-slate-400
         hover:bg-slate-100 dark:hover:bg-slate-700
         focus:ring-slate-500/20;
}

/* Danger 버튼 */
.btn-danger {
  @apply bg-red-500 hover:bg-red-600
         text-white shadow-lg shadow-red-500/30
         focus:ring-red-500/50;
}
```

---

### M4: 모달/다이얼로그 개선 (Secondary Goal)

#### 작업 목록

| ID | 작업 | 파일 | 의존성 |
|----|------|------|--------|
| M4-01 | 결과 모달 구조 개선 | index.html | M1-02 |
| M4-02 | 결과 통계 카드 추가 | index.html | M4-01 |
| M4-03 | 논문 미리보기 카드 개선 | index.html | M4-01 |
| M4-04 | 확인 다이얼로그 스타일 개선 | index.html | M1-02 |
| M4-05 | 토스트 알림 스타일 정제 | base.html | M1-01 |
| M4-06 | 모달 애니메이션 개선 | base.html | M4-01 |

#### 기술 상세

**M4-01: 결과 모달 구조**

```html
<div id="result-modal" class="modal-overlay">
  <div class="modal-container max-w-3xl">
    <!-- 헤더 -->
    <div class="modal-header">
      <div class="flex items-center gap-3">
        <div class="p-2 bg-primary-100 dark:bg-primary-900/50 rounded-xl">
          <svg class="w-5 h-5 text-primary-600 dark:text-primary-400">...</svg>
        </div>
        <div>
          <h3 class="modal-title" id="modal-title">검색 결과</h3>
          <p class="modal-subtitle" id="modal-subtitle">5건의 새 논문을 발견했습니다</p>
        </div>
      </div>
      <button class="modal-close-btn" aria-label="닫기">
        <svg>...</svg>
      </button>
    </div>

    <!-- 통계 카드 -->
    <div class="modal-stats">
      <div class="stat-card">
        <span class="stat-value">5</span>
        <span class="stat-label">검색된 논문</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">3</span>
        <span class="stat-label">신규 논문</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">100%</span>
        <span class="stat-label">번역 완료</span>
      </div>
    </div>

    <!-- 본문 -->
    <div class="modal-body" id="modal-body">
      <!-- 논문 카드들 -->
    </div>

    <!-- 푸터 -->
    <div class="modal-footer">
      <button class="btn btn-tertiary btn-md">닫기</button>
      <button class="btn btn-secondary btn-md">
        <svg>...</svg>
        이메일 발송
      </button>
      <a href="#" class="btn btn-primary btn-md">
        <svg>...</svg>
        HTML 다운로드
      </a>
    </div>
  </div>
</div>
```

---

### M5: 논문 목록 페이지 개편 (Secondary Goal)

#### 작업 목록

| ID | 작업 | 파일 | 의존성 |
|----|------|------|--------|
| M5-01 | 구독 정보 헤더 카드 개선 | articles.html | M1-02 |
| M5-02 | 통계 배지 디자인 개선 | articles.html | M1-01 |
| M5-03 | 논문 카드 헤더 개선 | articles.html | M1-02 |
| M5-04 | 저널 정보 스타일링 | articles.html | M5-03 |
| M5-05 | 초록 섹션 시각적 분리 | articles.html | M5-03 |
| M5-06 | 빈 상태 일러스트 개선 | articles.html | M1-02 |

#### 기술 상세

**M5-04: 저널 정보 스타일링**

```html
<div class="article-meta">
  <div class="meta-item">
    <svg class="meta-icon">...</svg>
    <span class="meta-authors">{{ article.authors | truncate_authors(3) }}</span>
  </div>
  <div class="meta-item meta-journal">
    <svg class="meta-icon">...</svg>
    <strong><em class="journal-name">{{ article.journal }}</em></strong>
    <span class="meta-separator">|</span>
    <span class="meta-date">{{ article.pub_date }}</span>
  </div>
  {% if article.doi %}
  <div class="meta-item">
    <a href="https://doi.org/{{ article.doi }}" target="_blank" class="doi-link">
      <svg class="meta-icon">...</svg>
      <span>{{ article.doi }}</span>
      <svg class="external-icon">...</svg>
    </a>
  </div>
  {% endif %}
</div>
```

**M5-05: 초록 섹션 분리**

```html
<div class="abstract-sections">
  <!-- 영문 원문 -->
  <div class="abstract-section abstract-english">
    <div class="section-header">
      <div class="section-icon bg-blue-500">
        <svg>...</svg>
      </div>
      <h4 class="section-title">English Abstract</h4>
    </div>
    <p class="section-content">{{ article.abstract_en }}</p>
  </div>

  <!-- 한글 요약 -->
  <div class="abstract-section abstract-korean">
    <div class="section-header">
      <div class="section-icon bg-primary-500">
        <svg>...</svg>
      </div>
      <h4 class="section-title">한글 요약</h4>
    </div>

    <div class="subsection-grid">
      {% if '방법' in abstract_ko %}
      <div class="subsection subsection-method">
        <div class="subsection-label">방법</div>
        <p class="subsection-content">...</p>
      </div>
      {% endif %}
      {% if '결과' in abstract_ko %}
      <div class="subsection subsection-result">
        <div class="subsection-label">결과</div>
        <p class="subsection-content">...</p>
      </div>
      {% endif %}
      {% if '결론' in abstract_ko %}
      <div class="subsection subsection-conclusion">
        <div class="subsection-label">결론</div>
        <p class="subsection-content">...</p>
      </div>
      {% endif %}
    </div>
  </div>
</div>
```

---

### M6: 용어 및 마무리 (Final Goal)

#### 작업 목록

| ID | 작업 | 파일 | 의존성 |
|----|------|------|--------|
| M6-01 | 폼 레이블 용어 변경 | index.html | M5 완료 |
| M6-02 | 버튼 텍스트 용어 변경 | index.html, articles.html | M5 완료 |
| M6-03 | 메시지 톤앤매너 개선 | index.html, base.html | M5 완료 |
| M6-04 | 빈 상태 메시지 개선 | index.html, articles.html | M5 완료 |
| M6-05 | 크로스 브라우저 테스트 | 모든 파일 | M6-04 |
| M6-06 | 다크 모드 검증 | 모든 파일 | M6-04 |
| M6-07 | 반응형 검증 | 모든 파일 | M6-04 |
| M6-08 | 접근성 검증 | 모든 파일 | M6-04 |

---

## 4. 의존성 그래프

```
M1 (기반 시스템)
  ├── M2 (메인 페이지)
  │     └── M3 (폼/버튼)
  │           └── M4 (모달)
  │                 └── M5 (논문 페이지)
  │                       └── M6 (용어/마무리)
  └── M3 (폼/버튼) ← 병렬 진행 가능
```

---

## 5. 위험 요소 및 대응

### 5.1 식별된 위험

| ID | 위험 | 영향도 | 발생 확률 | 대응 전략 |
|----|------|--------|----------|----------|
| R-01 | Tailwind CDN 버전 호환성 | 중간 | 낮음 | 특정 버전 고정 |
| R-02 | 다크 모드 색상 대비 미달 | 높음 | 중간 | WCAG 대비 검사 도구 사용 |
| R-03 | JavaScript 이벤트 핸들러 손상 | 높음 | 낮음 | 클래스명 변경 시 JS 동기화 |
| R-04 | 반응형 레이아웃 깨짐 | 중간 | 중간 | 다양한 뷰포트 테스트 |
| R-05 | 기존 SPEC 기능과 충돌 | 높음 | 낮음 | 관련 SPEC 검토 후 작업 |

### 5.2 완화 조치

**R-02 대응 (색상 대비)**:
- Chrome DevTools Lighthouse 접근성 검사 실행
- WCAG 2.1 AA 기준 4.5:1 대비 검증
- 다크 모드 전용 색상 변수 정의

**R-03 대응 (JS 호환성)**:
- HTML 클래스 변경 전 JavaScript 검색으로 의존성 확인
- 데이터 속성(data-*) 기반 선택자로 마이그레이션 고려
- 변경 후 기능 테스트 수행

---

## 6. 아키텍처 설계

### 6.1 CSS 아키텍처

```
base.html
├── CSS 변수 (색상, 간격, 그림자, 반경)
├── 공통 컴포넌트 클래스
│   ├── .card-* (카드 변형)
│   ├── .btn-* (버튼 변형)
│   ├── .input-* (입력 필드)
│   └── .modal-* (모달 관련)
├── 유틸리티 클래스
│   ├── .status-* (상태 배지)
│   ├── .abstract-* (초록 섹션)
│   └── .meta-* (메타 정보)
└── 애니메이션 클래스
    ├── .animate-fade-in
    ├── .animate-slide-up
    └── .animate-pulse-slow

index.html
├── base.html 확장
├── 구독 폼 스타일
├── 구독 카드 스타일
└── 모달 구조

articles.html
├── base.html 확장
├── 논문 카드 스타일
└── 초록 섹션 스타일
```

### 6.2 컴포넌트 구조

```
Component Hierarchy:
├── Layout
│   ├── Header (브랜딩, 네비게이션)
│   ├── Main (컨텐츠 영역)
│   └── Footer (저작권, 링크)
├── Card
│   ├── SubscriptionCard (구독 정보)
│   ├── ArticleCard (논문 정보)
│   └── StatCard (통계 정보)
├── Form
│   ├── InputField (텍스트, 이메일, 텍스트에어리어)
│   ├── Button (Primary, Secondary, Tertiary, Danger)
│   └── FormGroup (레이블 + 필드 + 도움말)
├── Modal
│   ├── ResultModal (검색 결과)
│   ├── ConfirmDialog (확인/삭제)
│   └── Toast (알림)
└── Badge
    ├── StatusBadge (활성/비활성)
    ├── CountBadge (개수)
    └── TagBadge (태그)
```

---

## 7. 검증 계획

### 7.1 단계별 검증

| 마일스톤 | 검증 항목 | 검증 방법 |
|---------|----------|----------|
| M1 | CSS 변수 정상 적용 | 브라우저 개발자 도구 |
| M2 | 레이아웃 반응형 | 320px~1920px 뷰포트 테스트 |
| M3 | 버튼/입력 상호작용 | 수동 인터랙션 테스트 |
| M4 | 모달 동작 | 열기/닫기/ESC 테스트 |
| M5 | 논문 카드 표시 | 실제 데이터로 렌더링 테스트 |
| M6 | 전체 통합 | E2E 시나리오 테스트 |

### 7.2 수락 기준

자세한 수락 기준은 `acceptance.md` 참조

---

## 8. 변경 이력

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|----------|
| 1.0.0 | 2026-01-14 | walehn | 초기 계획 작성 |
| 1.1.0 | 2026-01-14 | walehn | 구현 완료 - 모든 마일스톤 구현 완료 |
