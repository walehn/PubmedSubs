"""애플리케이션 설정 관리

환경변수와 설정 파일을 통합하여 관리합니다.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """애플리케이션 설정"""

    # 애플리케이션 기본 설정
    app_name: str = "PubMed 자동 검색 시스템"
    debug: bool = False

    # 서버 설정
    host: str = "0.0.0.0"
    port: int = 8000

    # 데이터베이스 설정
    database_url: str = "sqlite+aiosqlite:///./pubmed_subs.db"

    # NCBI PubMed API 설정
    entrez_api_key: str = ""  # 시스템 환경 변수 ENTREZ_API_KEY에서 자동 로드
    entrez_email: str = "walehn@gmail.com"

    # Ollama 설정 (레거시 - 하위 호환성 유지)
    ollama_base_url: str = "http://localhost:11434"
    ollama_query_model: str = "gemma3:27b"  # 쿼리 생성용
    ollama_translate_model: str = "gemma3:12b"  # 번역용

    # LLM 설정 (새로운 llama.cpp 서버 - OpenAI 호환 API)
    llm_base_url: str = "http://10.10.153.48:5100"
    llm_model: str = "gpt-oss-120b"
    llm_api_type: str = "openai"  # "ollama" 또는 "openai"
    llm_timeout: float = 1800.0  # 요청 타임아웃 (초) - 30분 (50개 이상 초록 번역 대응)
    llm_temperature: float = 0.1  # 생성 온도 (낮을수록 일관성) - MeSH 정확도를 위해 매우 낮게
    llm_max_tokens: int = 2048  # 최대 생성 토큰 수 (번역 출력 충분히 확보)

    # Gmail API 설정 (파일 경로)
    gmail_client_id_path: Path = Path("client_id.json")
    gmail_token_path: Path = Path("token.json")

    # 스케줄러 설정
    subscription_hour: int = 7  # 매일 오전 7시 실행
    subscription_minute: int = 0

    # 검색 설정
    max_results_per_search: int = 50  # 한 번에 가져올 최대 논문 수

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache
def get_settings() -> Settings:
    """설정 인스턴스를 반환합니다 (캐싱됨)"""
    return Settings()
