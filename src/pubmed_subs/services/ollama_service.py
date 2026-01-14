"""Ollama AI 서비스

자연어 쿼리를 PubMed 검색 쿼리로 변환하고,
영문 초록을 한글로 요약합니다.
"""

from __future__ import annotations

import logging
from typing import Optional  # noqa: UP035 - Pydantic 런타임에 필요

import httpx
from pydantic import BaseModel

from pubmed_subs.config import get_settings

logger = logging.getLogger(__name__)


class QueryGenerationResult(BaseModel):
    """쿼리 생성 결과"""

    pubmed_query: str
    explanation: str


class TranslationResult(BaseModel):
    """번역 결과"""

    summary: str
    method: Optional[str] = None
    result: Optional[str] = None
    conclusion: Optional[str] = None


class OllamaService:
    """Ollama AI 서비스 클래스

    Ollama API와 OpenAI 호환 API (llama.cpp 등)를 모두 지원합니다.
    llm_api_type 설정에 따라 적절한 API 형식을 사용합니다.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        # 레거시 Ollama 설정
        self.base_url = self.settings.ollama_base_url
        self.query_model = self.settings.ollama_query_model
        self.translate_model = self.settings.ollama_translate_model

        # 새로운 LLM 설정 (llama.cpp 서버 - OpenAI 호환 API)
        self.llm_base_url = self.settings.llm_base_url
        self.llm_model = self.settings.llm_model
        self.llm_api_type = self.settings.llm_api_type
        self.llm_timeout = self.settings.llm_timeout
        self.llm_temperature = self.settings.llm_temperature
        self.llm_max_tokens = self.settings.llm_max_tokens

    async def generate_pubmed_query(self, natural_query: str) -> QueryGenerationResult:
        """자연어를 PubMed 검색 쿼리로 변환

        Args:
            natural_query: 사용자가 입력한 자연어 검색 요청

        Returns:
            QueryGenerationResult: 생성된 PubMed 쿼리와 설명
        """
        # 영어 시스템 프롬프트 (Gemini 3 + GPT-5.2 피드백 통합)
        prompt = f"""You are an expert Biomedical Information Specialist and PubMed Search Strategist.
Convert user queries into precise PubMed Advanced Search strings using the algorithm below.

### ALGORITHM (5-Step Process):

**Step 1: Extract Core Concepts**
- Identify 2-4 main concepts from the query (avoid over-segmentation).
- Translate non-English input to English medical terms.

**Step 2: MeSH Mapping**
- Map each concept to official MeSH terms when available.
- Use MeSH Subheadings for specific intent: `"Disease/diagnosis"[MeSH]`, `"Disease/therapy"[MeSH]`
- **EXCEPTION**: If NO MeSH exists (e.g., "radiomics", new AI terms), skip MeSH and use [tiab] only. Do NOT hallucinate fake MeSH terms.

**Step 3: Synonym Expansion (3-5 per concept)**
- Use TRUNCATION (`*`) to capture word variants efficiently:
  - `diagnos*` covers: diagnosis, diagnostic, diagnosed
  - `prognos*` covers: prognosis, prognostic
  - `metasta*` covers: metastasis, metastases, metastatic
- Include: (1) Full term (2) Abbreviation (3) Common clinical term (4) British/American spelling
- Abbreviations MUST appear with full form: `"CT"[tiab] OR "Computed Tomography"[tiab]`
- Enclose multi-word phrases in quotes: `"deep learning"`, `"cardiovascular risk"`

**Step 4: Assemble Query**
- Structure: `("MeSH Term"[MeSH] OR "keyword1"[tiab] OR "keyword2*"[tiab])`
- Combine concept groups with AND.
- Limit to 2-4 AND groups for optimal recall.

**Step 5: Append Filters (if requested)**
- Date: `AND yyyy:yyyy[dp]` (current year: 2026)
- Study type: `Clinical Trial[pt]`, `Review[pt]`, `Meta-Analysis[pt]`, `Randomized Controlled Trial[pt]`
- Species: `AND Humans[MeSH]` (to exclude animal studies, if needed)
- Language: `AND english[lang]` (if English-only requested)

### KEY RULES:

1. **ENGLISH ONLY**: Output must be entirely in English, even for Korean/Chinese input.
2. **USE TRUNCATION**: Prefer `diagnos*` over listing `diagnosis OR diagnostic OR diagnosed`.
3. **PHRASE QUOTES**: Multi-word terms must use double quotes.
4. **MeSH FALLBACK**: No MeSH? Use [tiab] keywords only. Never invent MeSH terms.
5. **CONCEPT LIMIT**: Maximum 4 AND groups to maintain recall.

### MeSH REFERENCE (common mappings):

| Term | MeSH |
|------|------|
| Cancer | "Neoplasms"[MeSH] |
| Liver Cancer | "Liver Neoplasms"[MeSH] |
| Breast Cancer | "Breast Neoplasms"[MeSH] |
| Lung Cancer | "Lung Neoplasms"[MeSH] |
| Prostate Cancer | "Prostatic Neoplasms"[MeSH] |
| CT | "Tomography, X-Ray Computed"[MeSH] |
| MRI | "Magnetic Resonance Imaging"[MeSH] |
| AI | "Artificial Intelligence"[MeSH] |
| Deep Learning | "Deep Learning"[MeSH] |
| Diabetes | "Diabetes Mellitus"[MeSH] |
| Heart Attack | "Myocardial Infarction"[MeSH] |

### EXAMPLES:

Input: MRI for diagnosing prostate cancer in 2024
Output: (("Prostatic Neoplasms/diagnosis"[MeSH] OR "Prostate Cancer"[tiab] OR "Prostatic Carcinoma"[tiab]) AND ("Magnetic Resonance Imaging"[MeSH] OR "MRI"[tiab] OR "MR imaging"[tiab])) AND 2024:2024[dp]

Input: CT-based liver metastasis detection using deep learning
Output: (("Tomography, X-Ray Computed"[MeSH] OR "CT"[tiab] OR "Computed Tomography"[tiab]) AND ("Liver Neoplasms"[MeSH] OR "Liver metasta*"[tiab] OR "Hepatic metasta*"[tiab]) AND ("Deep Learning"[MeSH] OR "deep learning"[tiab] OR "neural network*"[tiab]))

Input: longitudinal brain MRI changes in Alzheimer's disease
Output: (("Longitudinal Studies"[MeSH] OR "longitudinal"[tiab] OR "follow-up"[tiab] OR "serial"[tiab]) AND ("Brain"[MeSH] OR "brain"[tiab] OR "cerebral"[tiab]) AND ("Magnetic Resonance Imaging"[MeSH] OR "MRI"[tiab]) AND ("Alzheimer Disease"[MeSH] OR "Alzheimer*"[tiab] OR "dementia"[tiab]))

Input: radiomics for predicting treatment response (Note: radiomics has no MeSH)
Output: (("radiomics"[tiab] OR "radiomic*"[tiab] OR "texture analysis"[tiab]) AND ("predict*"[tiab] OR "prognos*"[tiab]) AND ("treatment response"[tiab] OR "therap* response"[tiab]))

Input: 당뇨병 심혈관 위험 (Korean: diabetes cardiovascular risk)
Output: (("Diabetes Mellitus"[MeSH] OR "diabetes"[tiab] OR "diabetic"[tiab] OR "T2DM"[tiab]) AND ("Cardiovascular Diseases"[MeSH] OR "cardiovascular risk"[tiab] OR "heart disease"[tiab]))

Input: 유방암 면역치료 임상시험 (Korean: breast cancer immunotherapy clinical trial)
Output: (("Breast Neoplasms"[MeSH] OR "Breast Cancer"[tiab] OR "Breast Carcinoma"[tiab]) AND ("Immunotherapy"[MeSH] OR "immunotherap*"[tiab] OR "checkpoint inhibitor*"[tiab])) AND Clinical Trial[pt]

---
Convert the following query. Output ONLY the query string starting with parenthesis.
Use truncation (*) and English keywords only.

**User Query:** {natural_query}"""

        response = await self._generate(prompt, self.query_model)

        # 응답 파싱 - 쿼리만 추출 (접두사 제거)
        query = response.strip()

        # 혹시 모델이 접두사를 붙였을 경우 제거
        prefixes = ["QUERY:", "출력:", "Output:", "쿼리:"]
        for prefix in prefixes:
            if query.startswith(prefix):
                query = query[len(prefix) :].strip()
                break

        # 여러 줄인 경우 첫 번째 유효한 쿼리만 사용
        if "\n" in query:
            for line in query.split("\n"):
                line = line.strip()
                if line and line.startswith("("):
                    query = line
                    break

        return QueryGenerationResult(pubmed_query=query, explanation="AI가 생성한 PubMed 검색 쿼리")

    async def translate_abstract(self, abstract: str) -> TranslationResult:
        """영문 초록을 한글로 요약

        Args:
            abstract: 영문 초록

        Returns:
            TranslationResult: 한글 요약 (방법, 결과, 결론 구조화)
        """
        if not abstract or not abstract.strip():
            return TranslationResult(summary="초록이 없습니다.")

        prompt = f"""당신은 의학 논문 번역 전문가입니다.
다음 영문 초록을 한글로 요약해주세요.

## 번역 규칙:
1. 의학 용어는 대한의학회 표준 용어 사용
2. 약어는 첫 등장 시 풀어서 표기 (예: AI (인공지능))
3. 수치와 통계는 원문 그대로 유지
4. 초록에 없는 내용은 절대 추가하지 마세요

## 구조화 규칙:
- SUMMARY: 연구의 핵심 내용 (2-3문장, 필수)
- METHOD: 연구 설계 및 방법 (1-2문장, 초록에 있을 때만)
- RESULT: 주요 수치 결과 (1-2문장, 초록에 있을 때만)
- CONCLUSION: 저자의 결론 (1문장, 초록에 있을 때만)

## 영문 초록:
{abstract}

## 응답 형식:
SUMMARY: [필수]
METHOD: [선택 - 초록에 없으면 생략]
RESULT: [선택 - 초록에 없으면 생략]
CONCLUSION: [선택 - 초록에 없으면 생략]"""

        response = await self._generate(prompt, self.translate_model)

        # 응답 파싱
        lines = response.strip().split("\n")
        summary = ""
        method = None
        result = None
        conclusion = None

        for line in lines:
            if line.startswith("SUMMARY:"):
                summary = line.replace("SUMMARY:", "").strip()
            elif line.startswith("METHOD:"):
                method = line.replace("METHOD:", "").strip()
            elif line.startswith("RESULT:"):
                result = line.replace("RESULT:", "").strip()
            elif line.startswith("CONCLUSION:"):
                conclusion = line.replace("CONCLUSION:", "").strip()

        # 요약이 비어있으면 전체 응답을 요약으로 사용
        if not summary:
            summary = response.strip()

        return TranslationResult(
            summary=summary,
            method=method if method and method != "-" else None,
            result=result if result and result != "-" else None,
            conclusion=conclusion if conclusion and conclusion != "-" else None,
        )

    async def _generate(self, prompt: str, model: str) -> str:
        """API 타입에 따라 적절한 방식으로 텍스트 생성

        Args:
            prompt: 프롬프트
            model: 사용할 모델명

        Returns:
            str: 생성된 텍스트
        """
        # llm_api_type에 따라 적절한 API 호출
        if self.llm_api_type == "openai":
            return await self._generate_openai(prompt)
        else:
            return await self._generate_ollama(prompt, model)

    async def _generate_openai(self, prompt: str) -> str:
        """OpenAI 호환 API (llama.cpp 서버)를 호출하여 텍스트 생성

        503 에러(서버 과부하) 발생 시 지수 백오프로 재시도합니다.

        Args:
            prompt: 프롬프트

        Returns:
            str: 생성된 텍스트

        Raises:
            httpx.HTTPStatusError: 최대 재시도 횟수 초과 시
        """
        import asyncio  # 지연 임포트로 린터 이슈 방지

        max_retries = 5  # 공유 서버 환경에서 충분한 재시도
        base_delay = 5.0  # 초기 대기 시간 (초) - 서버 부하 완화

        # 디버그: 프롬프트 길이 확인
        prompt_chars = len(prompt)
        prompt_tokens_est = prompt_chars // 4  # 대략적인 토큰 수 추정
        logger.info(f"LLM 요청: 프롬프트 {prompt_chars}자 (약 {prompt_tokens_est} 토큰)")

        # 프록시 완전 우회: 환경변수(HTTP_PROXY 등)도 무시
        async with httpx.AsyncClient(
            timeout=self.llm_timeout,
            trust_env=False,  # 환경변수에서 프록시 설정 읽지 않음
        ) as client:
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    response = await client.post(
                        f"{self.llm_base_url}/v1/chat/completions",
                        json={
                            "model": self.llm_model,
                            "messages": [{"role": "user", "content": prompt}],
                            "temperature": self.llm_temperature,
                            "max_tokens": self.llm_max_tokens,
                            "stream": False,  # 명시적으로 스트리밍 비활성화
                        },
                    )
                    response.raise_for_status()
                    data = response.json()
                    # OpenAI 응답 형식: {"choices": [{"message": {"content": "..."}}]}
                    choices = data.get("choices", [])
                    if choices:
                        return choices[0].get("message", {}).get("content", "")
                    return ""

                except httpx.HTTPStatusError as e:
                    last_exception = e
                    # 503 (Service Unavailable) 에러만 재시도
                    if e.response.status_code == 503 and attempt < max_retries:
                        delay = base_delay * (2**attempt)  # 지수 백오프: 5, 10, 20초
                        # 디버그: 503 응답 본문 확인
                        response_body = e.response.text
                        logger.warning(
                            f"LLM 서버 503 에러. {delay}초 후 재시도... "
                            f"(시도 {attempt + 1}/{max_retries})\n"
                            f"응답 본문: {response_body[:500]}"
                        )
                        await asyncio.sleep(delay)
                        continue
                    raise

            # 모든 재시도 실패 시
            if last_exception:
                raise last_exception
            return ""

    async def _generate_ollama(self, prompt: str, model: str) -> str:
        """Ollama API를 호출하여 텍스트 생성 (레거시 지원)

        Args:
            prompt: 프롬프트
            model: 사용할 모델명

        Returns:
            str: 생성된 텍스트
        """
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,  # 일관된 출력을 위해 낮은 온도
                        "num_predict": 1024,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "")

    async def check_health(self) -> bool:
        """LLM 서비스 상태 확인

        llm_api_type에 따라 적절한 헬스 체크 엔드포인트 사용:
        - openai: /v1/models
        - ollama: /api/tags
        """
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                if self.llm_api_type == "openai":
                    # OpenAI 호환 API 헬스 체크
                    response = await client.get(f"{self.llm_base_url}/v1/models")
                else:
                    # Ollama API 헬스 체크
                    response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False
