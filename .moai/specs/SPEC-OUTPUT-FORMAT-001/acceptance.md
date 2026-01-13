# SPEC-OUTPUT-FORMAT-001: 인수 조건

## 메타데이터

| 필드 | 값 |
|------|-----|
| SPEC ID | SPEC-OUTPUT-FORMAT-001 |
| 문서 유형 | 인수 조건 (Acceptance Criteria) |
| 관련 SPEC | spec.md, plan.md |
| 생성일 | 2026-01-14 |
| 담당 | expert-testing |

---

## 1. 요구사항별 테스트 시나리오

### 1.1 영어 원문 초록 표시 [REQ-U01, REQ-N02]

#### AC-1.1.1: 영어 초록 항상 표시 확인 {#영어초록표시}

```gherkin
Feature: 영어 원문 초록 항상 표시
  사용자가 논문 결과를 볼 때 영어 초록이 항상 펼쳐진 상태로 표시되어야 한다

  Scenario: 논문 상세 페이지에서 영어 초록 확인
    Given 사용자가 구독의 논문 목록 페이지("/articles/{subscription_id}")에 접근한다
    And 검색된 논문 중 영어 초록이 있는 논문이 1개 이상 존재한다
    When 페이지가 로드된다
    Then 영어 초록 섹션이 접힌 상태(details 요소) 없이 펼쳐져 표시된다
    And 영어 초록 섹션 헤더에 "영문 초록" 또는 "Original Abstract" 텍스트가 표시된다
    And 영어 초록 내용이 완전히 visible 상태이다

  Scenario: 영어 초록이 없는 논문 처리
    Given 사용자가 논문 목록 페이지에 접근한다
    And 검색된 논문 중 영어 초록이 없는 논문이 존재한다
    When 페이지가 로드된다
    Then 해당 논문에는 영어 초록 섹션이 표시되지 않는다
    And "초록 없음" 또는 빈 상태 메시지가 표시된다
```

#### AC-1.1.2: 접힌 요소 부재 확인

```gherkin
  Scenario: details 요소 미사용 확인
    Given 사용자가 논문 목록 페이지에 접근한다
    When 페이지 DOM을 검사한다
    Then 영어 초록 영역에 <details> 또는 <summary> 요소가 존재하지 않는다
    And "영문 초록 보기" 클릭 유도 텍스트가 존재하지 않는다
```

---

### 1.2 저널명 스타일링 [REQ-U02]

#### AC-1.2.1: 저널명 Bold Italic 스타일 확인 {#저널명스타일링}

```gherkin
Feature: 저널명 스타일링
  저널명이 Bold Italic 스타일로 표시되고 출판일과 구분자로 분리되어야 한다

  Scenario: 저널명 스타일 확인
    Given 사용자가 논문 목록 페이지에 접근한다
    And 논문 "Radiology"가 저널명으로 존재한다
    When 페이지가 로드된다
    Then 저널명 "Radiology"가 Bold 스타일(font-weight: bold 또는 font-bold 클래스)로 표시된다
    And 저널명이 Italic 스타일(font-style: italic 또는 italic 클래스)로 표시된다
    And 저널명과 출판일 사이에 "|" 구분자가 표시된다

  Scenario: 저널명 없는 논문 처리
    Given 논문에 저널명이 없다
    When 페이지가 로드된다
    Then 저널명 영역에 "저널 정보 없음" 또는 빈 상태로 표시된다
    And 구분자 "|"도 표시되지 않는다
```

---

### 1.3 한글 번역 섹션 분리 [REQ-U03, REQ-S02]

#### AC-1.3.1: 섹션별 박스 분리 표시 {#한글섹션분리}

```gherkin
Feature: 한글 번역 섹션 분리
  한글 번역의 방법/결과/결론이 별도 박스로 시각적으로 분리되어 표시되어야 한다

  Scenario: 전체 섹션이 있는 번역 표시
    Given 논문의 한글 번역에 요약, 방법, 결과, 결론 섹션이 모두 포함되어 있다
    When 논문 목록 페이지가 로드된다
    Then 요약(Summary) 섹션이 별도 박스로 표시된다
    And 방법(Method) 섹션이 별도 박스로 표시된다
    And 결과(Result) 섹션이 별도 박스로 표시된다
    And 결론(Conclusion) 섹션이 별도 박스로 표시된다
    And 각 박스에 해당 섹션명 헤더가 표시된다

  Scenario: 부분 섹션만 있는 번역 표시
    Given 논문의 한글 번역에 요약과 결론만 포함되어 있다
    And 방법과 결과 섹션은 없다
    When 논문 목록 페이지가 로드된다
    Then 요약(Summary) 섹션 박스가 표시된다
    And 결론(Conclusion) 섹션 박스가 표시된다
    And 방법(Method) 섹션 박스는 표시되지 않는다
    And 결과(Result) 섹션 박스는 표시되지 않는다

  Scenario: 요약만 있는 번역 표시
    Given 논문의 한글 번역에 요약만 포함되어 있다
    When 논문 목록 페이지가 로드된다
    Then 요약(Summary) 섹션 박스만 표시된다
    And 방법/결과/결론 박스는 표시되지 않는다
```

---

### 1.4 즉시 실행 결과 저장 [REQ-E01]

#### AC-1.4.1: 검색 결과 세션 저장 {#즉시실행-결과저장}

```gherkin
Feature: 즉시 실행 결과 세션 저장
  즉시 실행 시 검색 결과가 세션에 저장되어 이후 작업에 재사용되어야 한다

  Scenario: 즉시 실행 후 결과 저장
    Given 사용자가 AI 쿼리 생성을 완료했다
    And 유효한 PubMed 쿼리가 생성되었다
    When 사용자가 "즉시 실행" 버튼을 클릭한다
    And 검색이 성공하여 논문 3건이 반환된다
    Then 검색 결과가 JavaScript 변수에 저장된다
    And 검색 결과가 sessionStorage에 백업 저장된다
    And HTML 다운로드 버튼이 활성화된다
    And 이메일 발송 버튼이 활성화된다

  Scenario: 검색 결과 없을 때 처리
    Given 사용자가 AI 쿼리 생성을 완료했다
    When 사용자가 "즉시 실행" 버튼을 클릭한다
    And 검색 결과가 0건이다
    Then "검색 결과가 없습니다" 메시지가 표시된다
    And HTML 다운로드 버튼이 비활성화 상태를 유지한다
    And 이메일 발송 버튼이 비활성화 상태를 유지한다
```

---

### 1.5 HTML 다운로드 [REQ-E02, REQ-E04, REQ-N03]

#### AC-1.5.1: HTML 다운로드 기능 {#HTML다운로드}

```gherkin
Feature: HTML 다운로드
  사용자가 검색 결과를 HTML 파일로 다운로드할 수 있어야 한다

  Scenario: 성공적인 HTML 다운로드
    Given 사용자가 즉시 실행을 완료하여 논문 5건이 검색되었다
    And 검색 결과가 세션에 저장되어 있다
    When 사용자가 "HTML 다운로드" 버튼을 클릭한다
    Then HTML 파일 다운로드가 3초 이내에 시작된다
    And 다운로드된 파일의 Content-Type이 "text/html"이다
    And 파일명이 "PubMed_Results_"로 시작한다
    And 파일명에 타임스탬프가 포함된다

  Scenario: HTML 파일 내용 검증
    Given 사용자가 HTML 파일을 다운로드했다
    When 다운로드된 HTML 파일을 열어본다
    Then 검색된 모든 논문(5건)이 포함되어 있다
    And 각 논문에 영어 초록이 표시되어 있다
    And 각 논문의 한글 번역이 섹션별로 분리되어 있다
    And 저널명이 Bold Italic 스타일로 표시되어 있다
    And 인쇄용 CSS 스타일이 포함되어 있다

  Scenario: 검색 결과 없이 다운로드 시도
    Given 세션에 검색 결과가 없다
    When 사용자가 HTML 다운로드 버튼을 확인한다
    Then 버튼이 비활성화(disabled) 상태이다
```

#### AC-1.5.2: HTML 형식 생성 검증 {#HTML형식생성}

```gherkin
  Scenario: 개선된 출력 형식 적용 확인
    Given 사용자가 HTML 다운로드를 요청한다
    When HTML 파일이 생성된다
    Then HTML에 원본 API 응답 JSON이 그대로 포함되지 않는다
    And HTML이 가공된 레이아웃으로 구성되어 있다
    And 각 논문이 개별 article 요소로 구분되어 있다
```

---

### 1.6 이메일 발송 최적화 [REQ-E03, REQ-N01]

#### AC-1.6.1: 세션 데이터 재사용 {#세션데이터재사용}

```gherkin
Feature: 이메일 발송 최적화
  이메일 발송 시 세션에 저장된 데이터를 재사용하여 중복 API 호출을 방지해야 한다

  Scenario: 캐시된 데이터로 이메일 발송
    Given 사용자가 즉시 실행을 완료하여 논문 3건이 검색되었다
    And 검색 결과가 세션에 저장되어 있다
    And 이메일 주소 "test@example.com"이 입력되어 있다
    When 사용자가 "이메일 발송" 버튼을 클릭한다
    Then PubMed API 호출이 발생하지 않는다
    And AI 번역 API 호출이 발생하지 않는다
    And 세션에 저장된 3건의 논문이 이메일로 발송된다
    And 이메일 발송 성공 메시지가 표시된다

  Scenario: 캐시 없이 이메일 발송 시도
    Given 세션에 검색 결과가 없다
    When 사용자가 "이메일 발송" 버튼을 확인한다
    Then 버튼이 비활성화(disabled) 상태이다
```

#### AC-1.6.2: 중복 API 호출 방지 검증 {#중복호출방지}

```gherkin
  Scenario: 이메일 발송 시 API 호출 없음 확인
    Given 사용자가 즉시 실행을 완료했다
    And 브라우저 네트워크 탭을 모니터링한다
    When 사용자가 "이메일 발송" 버튼을 클릭한다
    Then /search-once 또는 /send-email-once로의 PubMed 검색 요청이 발생하지 않는다
    And /send-email-cached 또는 캐시 기반 엔드포인트만 호출된다
```

#### AC-1.6.3: 이메일 재사용 데이터 정확성 {#이메일재사용}

```gherkin
  Scenario: 이메일 내용과 화면 표시 일치
    Given 사용자가 즉시 실행으로 논문 3건을 검색했다
    And 화면에 표시된 논문 제목이 "A", "B", "C"이다
    When 사용자가 이메일 발송을 완료한다
    Then 발송된 이메일에 동일한 논문 "A", "B", "C"가 포함된다
    And 이메일의 한글 번역이 화면 표시와 동일하다
```

---

### 1.7 조건부 섹션 표시 [REQ-S02]

#### AC-1.7.1: 조건부 섹션 표시 검증 {#조건부섹션표시}

```gherkin
Feature: 조건부 섹션 표시
  번역 섹션이 없는 경우 해당 박스를 표시하지 않아야 한다

  Scenario: 방법 섹션만 없는 경우
    Given 논문 한글 번역에 【방법】 섹션이 없다
    And 【결과】, 【결론】 섹션은 있다
    When 논문 상세가 표시된다
    Then 방법(Method) 박스는 표시되지 않는다
    And 결과(Result) 박스와 결론(Conclusion) 박스는 표시된다

  Scenario: 모든 세부 섹션이 없는 경우
    Given 논문 한글 번역에 요약만 있고 【방법】, 【결과】, 【결론】이 없다
    When 논문 상세가 표시된다
    Then 요약(Summary) 박스만 표시된다
    And 빈 박스가 표시되지 않는다
```

---

### 1.8 버튼 활성화 조건 [REQ-S03]

#### AC-1.8.1: 버튼 상태 관리 {#버튼활성화조건}

```gherkin
Feature: 버튼 활성화 조건
  검색 결과가 없으면 HTML 다운로드 및 이메일 발송 버튼을 비활성화해야 한다

  Scenario: 초기 상태 - 버튼 비활성화
    Given 사용자가 메인 페이지를 처음 방문한다
    And 세션에 검색 결과가 없다
    When 페이지가 로드된다
    Then HTML 다운로드 버튼이 disabled 상태이다
    And 이메일 발송 버튼이 disabled 상태이다

  Scenario: 검색 후 - 버튼 활성화
    Given 사용자가 즉시 실행을 완료했다
    And 논문 2건이 검색되었다
    When 결과 모달이 표시된다
    Then HTML 다운로드 버튼이 enabled 상태로 변경된다
    And 이메일 발송 버튼이 enabled 상태로 변경된다

  Scenario: 페이지 새로고침 후 sessionStorage 복원
    Given 사용자가 즉시 실행을 완료하여 결과가 sessionStorage에 저장되었다
    When 사용자가 페이지를 새로고침한다
    Then sessionStorage에서 결과가 복원된다
    And HTML 다운로드 버튼이 enabled 상태이다
    And 이메일 발송 버튼이 enabled 상태이다
```

---

### 1.9 HTML 가공 [REQ-N03]

#### AC-1.9.1: 원본 API 응답 미포함 확인 {#HTML가공}

```gherkin
Feature: HTML 다운로드 형식 가공
  다운로드된 HTML에 원본 API 응답이 그대로 출력되지 않아야 한다

  Scenario: JSON 데이터 미포함 확인
    Given 사용자가 HTML 다운로드를 완료했다
    When 다운로드된 HTML 파일의 소스를 확인한다
    Then HTML 내에 {"pmid":, "abstract_en":, "abstract_ko": 형식의 원본 JSON이 없다
    And 모든 데이터가 HTML 태그로 감싸져 표시된다

  Scenario: 가공된 레이아웃 확인
    Given 사용자가 HTML 다운로드를 완료했다
    When 브라우저에서 HTML 파일을 열어본다
    Then 헤더에 검색 쿼리와 생성 일시가 표시된다
    And 각 논문이 카드 형태로 구분되어 표시된다
    And 푸터에 "PubMed 자동 검색 시스템" 안내 문구가 표시된다
```

---

## 2. 엣지 케이스 테스트

### 2.1 데이터 무결성

```gherkin
Feature: 엣지 케이스 처리

  Scenario: 특수문자가 포함된 제목 처리
    Given 논문 제목에 "<script>alert('xss')</script>"가 포함되어 있다
    When HTML 다운로드를 수행한다
    Then 특수문자가 이스케이프 처리되어 스크립트가 실행되지 않는다

  Scenario: 매우 긴 초록 처리
    Given 논문의 영어 초록이 10,000자를 초과한다
    When 논문 목록이 표시된다
    Then 초록이 잘리지 않고 완전히 표시된다
    And 페이지 레이아웃이 깨지지 않는다

  Scenario: 유니코드 문자 처리
    Given 논문 제목에 한국어, 일본어, 이모지가 포함되어 있다
    When HTML 다운로드를 수행한다
    Then 모든 유니코드 문자가 올바르게 인코딩되어 표시된다
```

### 2.2 네트워크 오류

```gherkin
  Scenario: 다운로드 중 네트워크 오류
    Given 사용자가 HTML 다운로드를 시작했다
    When 다운로드 중 네트워크 연결이 끊어진다
    Then 에러 메시지 "다운로드에 실패했습니다. 다시 시도해주세요."가 표시된다
    And 버튼이 다시 활성화 상태로 복귀한다

  Scenario: 이메일 발송 중 서버 오류
    Given 사용자가 이메일 발송을 시작했다
    When Gmail API에서 오류가 발생한다
    Then 에러 메시지가 사용자에게 표시된다
    And 검색 결과 데이터는 세션에 유지된다
```

---

## 3. 품질 게이트

### 3.1 기능 완성도

| 항목 | 기준 | 측정 방법 |
|------|------|----------|
| 영어 초록 표시 | 100% 논문에서 펼침 상태 | UI 자동화 테스트 |
| 저널 스타일링 | 모든 저널명에 Bold Italic 적용 | CSS 검증 테스트 |
| 섹션 분리 | 【방법】【결과】【결론】 구분 파싱 성공률 95% 이상 | 단위 테스트 |
| HTML 다운로드 | 3초 이내 다운로드 시작 | 성능 테스트 |
| 이메일 최적화 | 중복 API 호출 0회 | 네트워크 모니터링 |

### 3.2 성능 기준

| 항목 | 기준 | 현재 | 목표 |
|------|------|------|------|
| 이메일 발송 응답 시간 | P95 | ~60초 (API 재호출) | <5초 (캐시 사용) |
| HTML 다운로드 시간 | P95 | N/A | <3초 |
| 페이지 렌더링 | 10개 논문 | ~1초 | <1.5초 |

### 3.3 테스트 커버리지

| 항목 | 기준 |
|------|------|
| 단위 테스트 | 신규 함수 85% 이상 |
| 통합 테스트 | 주요 플로우 100% |
| E2E 테스트 | 핵심 시나리오 3개 이상 |

---

## 4. Definition of Done

### 4.1 각 태스크 완료 기준

- [ ] 코드 구현 완료
- [ ] 단위 테스트 통과
- [ ] 코드 리뷰 완료
- [ ] UI/UX 검증 완료
- [ ] 관련 문서 업데이트

### 4.2 마일스톤 완료 기준

- [ ] 모든 태스크 완료
- [ ] 통합 테스트 통과
- [ ] 성능 기준 충족
- [ ] 하위 호환성 검증

### 4.3 SPEC 전체 완료 기준

- [ ] 모든 마일스톤 완료
- [ ] E2E 테스트 통과
- [ ] 사용자 수용 테스트(UAT) 완료
- [ ] 문서화 완료 (README 업데이트)
- [ ] 배포 완료

---

## 5. 추적성 태그

```
[SPEC-OUTPUT-FORMAT-001/acceptance.md]
├── AC-1.1.1 → [REQ-U01, REQ-N02] #영어초록표시
├── AC-1.2.1 → [REQ-U02] #저널명스타일링
├── AC-1.3.1 → [REQ-U03, REQ-S02] #한글섹션분리
├── AC-1.4.1 → [REQ-E01] #즉시실행-결과저장
├── AC-1.5.1 → [REQ-E02, REQ-N03] #HTML다운로드
├── AC-1.5.2 → [REQ-E04] #HTML형식생성
├── AC-1.6.1 → [REQ-E03] #세션데이터재사용
├── AC-1.6.2 → [REQ-N01] #중복호출방지
├── AC-1.6.3 → [REQ-E03] #이메일재사용
├── AC-1.7.1 → [REQ-S02] #조건부섹션표시
├── AC-1.8.1 → [REQ-S03] #버튼활성화조건
└── AC-1.9.1 → [REQ-N03] #HTML가공
```
