# SPEC-RUNNOW-FIX-001: 구현 계획

## 개요

이 문서는 "즉시 실행" 버튼 오류 수정을 위한 구현 계획을 정의합니다.

**SPEC 참조**: [SPEC-RUNNOW-FIX-001](./spec.md)

---

## 마일스톤

### Milestone 1: ajaxRequest Accept 헤더 수정 [우선순위: High]

**목표**: 모든 AJAX 요청에 `Accept: application/json` 헤더 추가

**태스크**:

| ID | 태스크 | 상태 | 담당 |
|----|--------|------|------|
| M1-T1 | `base.html`의 `ajaxRequest()` 함수 분석 | Pending | expert-frontend |
| M1-T2 | fetchOptions에 Accept 헤더 추가 | Pending | expert-frontend |
| M1-T3 | 기존 AJAX 호출 테스트 (generate-query, subscribe 등) | Pending | expert-frontend |

**변경 파일**:
- `src/pubmed_subs/templates/base.html`

**기술 접근**:
```javascript
// 수정 전 (라인 320-325)
const fetchOptions = {
    method,
    signal: controller.signal,
    headers: { ...headers }
};

// 수정 후
const fetchOptions = {
    method,
    signal: controller.signal,
    headers: {
        'Accept': 'application/json',
        ...headers
    }
};
```

**검증 기준**:
- 모든 기존 AJAX 기능이 정상 동작
- `/subscribe` 요청 시 JSON 응답 수신 확인
- 콘솔에 "Unexpected token '<'" 오류 없음

---

### Milestone 2: /search-once 엔드포인트 생성 [우선순위: High]

**목표**: 구독 생성 없이 검색만 수행하는 API 엔드포인트 추가

**태스크**:

| ID | 태스크 | 상태 | 담당 |
|----|--------|------|------|
| M2-T1 | 엔드포인트 함수 스캐폴딩 | Pending | expert-backend |
| M2-T2 | PubMed 검색 로직 구현 | Pending | expert-backend |
| M2-T3 | 논문 상세 정보 조회 구현 | Pending | expert-backend |
| M2-T4 | JSON 응답 포맷 정의 | Pending | expert-backend |
| M2-T5 | 에러 핸들링 추가 | Pending | expert-backend |
| M2-T6 | 단위 테스트 작성 | Pending | expert-backend |

**변경 파일**:
- `src/pubmed_subs/api/routes.py`
- `tests/test_services.py` (테스트 추가)

**기술 접근**:
```python
@router.post("/search-once")
async def search_once(
    request: Request,
    pubmed_query: str = Form(...),
    max_results: int = Form(10),
):
    """일회성 PubMed 검색 (구독 생성 없음)

    데이터베이스에 저장하지 않고 검색 결과만 반환합니다.
    """
    try:
        # PubMed 검색
        pmids = await pubmed_service.search(
            query=pubmed_query,
            max_results=max_results,
        )

        if not pmids:
            return {
                "success": True,
                "count": 0,
                "articles": [],
            }

        # 논문 상세 정보 조회
        articles = await pubmed_service.fetch_articles(pmids)

        return {
            "success": True,
            "count": len(articles),
            "articles": [
                {
                    "pmid": a.pmid,
                    "title": a.title,
                    "authors": a.authors,
                    "journal": a.journal,
                    "pub_date": a.pub_date,
                    "abstract": a.abstract,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{a.pmid}/",
                }
                for a in articles
            ],
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"검색 실패: {str(e)}"
        ) from e
```

**검증 기준**:
- `POST /search-once` 요청 시 JSON 응답 반환
- 데이터베이스에 신규 레코드 생성 없음
- 유효하지 않은 쿼리에 대한 적절한 에러 응답

---

### Milestone 3: "즉시 실행" 버튼 핸들러 수정 [우선순위: High]

**목표**: 폼의 "즉시 실행" 버튼이 `/search-once` 호출하도록 변경

**태스크**:

| ID | 태스크 | 상태 | 담당 |
|----|--------|------|------|
| M3-T1 | 기존 이벤트 핸들러 분석 | Pending | expert-frontend |
| M3-T2 | `/search-once` 호출로 변경 | Pending | expert-frontend |
| M3-T3 | 모달 결과 표시 로직 구현 | Pending | expert-frontend |
| M3-T4 | 로딩 상태 메시지 수정 | Pending | expert-frontend |
| M3-T5 | 에러 핸들링 업데이트 | Pending | expert-frontend |

**변경 파일**:
- `src/pubmed_subs/templates/index.html`

**기술 접근**:
```javascript
// 수정 전: /subscribe 호출
document.getElementById('run-now-btn').addEventListener('click', async function() {
    // ...
    const formData = new FormData(subscriptionForm);
    const data = await ajaxRequest('/subscribe', {
        method: 'POST',
        body: formData,
        timeout: 60000
    });
    // 페이지 리로드
    setTimeout(() => window.location.reload(), 1000);
});

// 수정 후: /search-once 호출
document.getElementById('run-now-btn').addEventListener('click', async function() {
    const runNowBtn = this;
    const pubmedQuery = document.getElementById('pubmed_query').value;

    if (!pubmedQuery) {
        showToast('먼저 AI 쿼리를 생성해주세요.', 'warning');
        return;
    }

    if (runNowBtn.disabled) return;

    const progressMessages = [
        { time: 0, text: '논문 검색 중...' },
        { time: 5, text: 'PubMed에서 논문을 가져오고 있습니다...' },
        { time: 10, text: '거의 완료되었습니다...' }
    ];

    const stopProgress = setLoadingWithProgress(runNowBtn, true, '논문 검색 중...', progressMessages);

    try {
        const formData = new FormData();
        formData.append('pubmed_query', pubmedQuery);
        formData.append('max_results', '10');

        const data = await ajaxRequest('/search-once', {
            method: 'POST',
            body: formData,
            timeout: 30000
        });

        if (data.success) {
            showModal(
                `검색 결과 (${data.count}건)`,
                data.count > 0
                    ? '아래는 검색된 논문 목록입니다. 구독하려면 "구독하기" 버튼을 클릭하세요.'
                    : '검색 결과가 없습니다. 쿼리를 수정해보세요.',
                data.articles
            );
        } else {
            throw new AjaxError(data.message || '검색에 실패했습니다.');
        }
    } catch (error) {
        console.error('Search once error:', error);
        showToast(error.message || '오류가 발생했습니다.', 'error');
    } finally {
        if (stopProgress) stopProgress();
        setLoadingWithProgress(runNowBtn, false);
    }
});
```

**검증 기준**:
- "즉시 실행" 클릭 시 모달에 검색 결과 표시
- 구독 목록에 새 항목 추가 안 됨
- 페이지 리로드 없음
- 로딩 상태 표시 정상 동작

---

## 기술 아키텍처

### 데이터 흐름

```
[사용자]
    |
    v
[AI 쿼리 생성 버튼] --> /generate-query --> pubmed_query 생성
    |
    +-- ["즉시 실행" 버튼] --> /search-once --> 모달에 결과 표시 (저장 안 함)
    |
    +-- ["구독하기" 버튼] --> /subscribe --> DB 저장 + 페이지 리로드
```

### 엔드포인트 비교

| 엔드포인트 | 목적 | DB 저장 | 응답 |
|------------|------|---------|------|
| `/subscribe` | 새 구독 생성 | Yes | JSON/Redirect |
| `/search-once` | 일회성 검색 | No | JSON only |
| `/run-now/{id}` | 기존 구독 실행 | Yes | JSON |

---

## 리스크 및 대응

### 리스크 1: PubMed API 응답 지연

**영향**: 사용자 경험 저하
**확률**: 중간
**대응**:
- 타임아웃 설정 (30초)
- 진행 상태 메시지 표시
- 재시도 옵션 제공

### 리스크 2: 대량 검색 결과

**영향**: 응답 시간 증가, 메모리 사용량 증가
**확률**: 낮음
**대응**:
- `max_results` 파라미터로 결과 수 제한 (기본 10건)
- 클라이언트에서 최대값 제한

### 리스크 3: 기존 기능 회귀

**영향**: 다른 버튼 동작 오류
**확률**: 낮음
**대응**:
- Accept 헤더 추가 후 모든 AJAX 기능 테스트
- 기존 테스트 케이스 실행

---

## 테스트 전략

### 단위 테스트

| 테스트 케이스 | 대상 | 예상 결과 |
|--------------|------|-----------|
| test_search_once_valid_query | /search-once | 200 OK, articles 배열 반환 |
| test_search_once_empty_result | /search-once | 200 OK, count=0 |
| test_search_once_invalid_query | /search-once | 적절한 에러 응답 |

### 통합 테스트

| 테스트 시나리오 | 검증 항목 |
|----------------|-----------|
| "즉시 실행" 전체 흐름 | 쿼리 생성 -> 즉시 실행 -> 모달 표시 |
| "구독하기" 전체 흐름 | 쿼리 생성 -> 구독 -> DB 저장 확인 |

---

## 추적성

```
[SPEC-RUNNOW-FIX-001]
[M1][M2][M3]
```

---

## 변경 이력

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0 | 2026-01-13 | workflow-spec | 초기 계획 작성 |
