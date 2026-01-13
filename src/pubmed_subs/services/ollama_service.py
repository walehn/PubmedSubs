"""Ollama AI 서비스

자연어 쿼리를 PubMed 검색 쿼리로 변환하고,
영문 초록을 한글로 요약합니다.
"""

from __future__ import annotations

from typing import Optional  # noqa: UP035 - Pydantic 런타임에 필요

import httpx
from pydantic import BaseModel

from pubmed_subs.config import get_settings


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
        prompt = f"""당신은 PubMed 검색 전문가입니다.
사용자의 자연어 요청을 정확한 PubMed 검색 쿼리로 변환해주세요.

## 쿼리 작성 규칙:
1. MeSH (Medical Subject Headings) 용어를 우선 사용하세요
2. MeSH 용어는 [MeSH] 태그를 붙여주세요 (예: "Diabetes Mellitus"[MeSH])
3. 자유 텍스트 키워드는 [tiab]로 제목/초록 검색하고, 동의어를 OR로 연결하세요
4. 최신 연구를 위해 기본적으로 최근 5년 날짜 필터를 추가하세요
5. 논리 연산자(AND, OR, NOT)를 적절히 사용하세요

## PubMed 검색 연산자:
- AND, OR, NOT (논리 연산자)
- [MeSH] - MeSH 용어 (의학 표준 용어)
- [tiab] - 제목/초록에서 검색
- [pt] - 출판 유형 (Review, Clinical Trial 등)
- "YYYY"[Date - Publication] : "YYYY"[Date - Publication] - 날짜 범위

## 예시:
요청: "당뇨병 환자의 심혈관 위험에 대한 최신 연구"
QUERY: ("Diabetes Mellitus"[MeSH]) AND ("Cardiovascular Diseases"[MeSH] OR "Heart Disease Risk Factors"[MeSH]) AND (risk reduction[tiab] OR prevention[tiab]) AND ("2020"[Date - Publication] : "3000"[Date - Publication])
EXPLANATION: 당뇨병(Diabetes Mellitus)과 심혈관 질환(Cardiovascular Diseases) MeSH 용어를 조합하고, 위험 감소/예방 관련 키워드를 추가하여 2020년 이후 출판물로 제한했습니다.

요청: "유방암 면역치료 임상시험"
QUERY: ("Breast Neoplasms"[MeSH]) AND ("Immunotherapy"[MeSH]) AND (Clinical Trial[pt] OR Randomized Controlled Trial[pt])
EXPLANATION: 유방암(Breast Neoplasms)과 면역치료(Immunotherapy) MeSH 용어를 사용하고, 출판 유형을 임상시험으로 제한했습니다.

## 사용자 요청:
{natural_query}

## 응답 형식:
QUERY: [PubMed 검색 쿼리]
EXPLANATION: [쿼리 구조 설명 (한글)]"""

        response = await self._generate(prompt, self.query_model)

        # 응답 파싱
        lines = response.strip().split("\n")
        query = ""
        explanation = ""

        for line in lines:
            if line.startswith("QUERY:"):
                query = line.replace("QUERY:", "").strip()
            elif line.startswith("EXPLANATION:"):
                explanation = line.replace("EXPLANATION:", "").strip()

        # 쿼리가 비어있으면 전체 응답을 쿼리로 사용
        if not query:
            query = response.strip()
            explanation = "AI가 생성한 검색 쿼리입니다."

        return QueryGenerationResult(pubmed_query=query, explanation=explanation)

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
가능하다면 방법(Method), 결과(Result), 결론(Conclusion)으로 구조화해주세요.

영문 초록:
{abstract}

다음 형식으로 응답해주세요:
SUMMARY: [전체 한글 요약 (2-3문장)]
METHOD: [연구 방법 요약 (선택사항)]
RESULT: [주요 결과 요약 (선택사항)]
CONCLUSION: [결론 요약 (선택사항)]

형식을 지켜서 응답해주세요:"""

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

        Args:
            prompt: 프롬프트

        Returns:
            str: 생성된 텍스트
        """
        async with httpx.AsyncClient(timeout=self.llm_timeout) as client:
            response = await client.post(
                f"{self.llm_base_url}/v1/chat/completions",
                json={
                    "model": self.llm_model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": self.llm_temperature,
                    "max_tokens": self.llm_max_tokens,
                },
            )
            response.raise_for_status()
            data = response.json()
            # OpenAI 응답 형식: {"choices": [{"message": {"content": "..."}}]}
            choices = data.get("choices", [])
            if choices:
                return choices[0].get("message", {}).get("content", "")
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
