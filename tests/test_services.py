"""서비스 모듈 테스트"""

from unittest.mock import AsyncMock, patch

import pytest

from pubmed_subs.config import get_settings
from pubmed_subs.services.ollama_service import OllamaService
from pubmed_subs.services.pubmed_service import PubMedService


class TestOllamaService:
    """Ollama 서비스 테스트"""

    @pytest.fixture
    def service(self):
        return OllamaService()

    @pytest.mark.asyncio
    async def test_health_check(self, service):
        """Ollama 서비스 상태 확인"""
        # Ollama가 실행 중이 아니면 False 반환
        result = await service.check_health()
        assert isinstance(result, bool)


class TestOllamaServiceOpenAI:
    """OpenAI API 포맷 테스트"""

    @pytest.fixture
    def openai_service(self):
        """OpenAI API 타입으로 설정된 서비스"""
        with patch("pubmed_subs.services.ollama_service.get_settings") as mock_settings:
            mock_settings.return_value.llm_base_url = "http://10.10.153.48:5100"
            mock_settings.return_value.llm_model = "gpt-oss-120b"
            mock_settings.return_value.llm_api_type = "openai"
            mock_settings.return_value.llm_timeout = 120.0
            mock_settings.return_value.llm_temperature = 0.3
            mock_settings.return_value.llm_max_tokens = 1024
            # 레거시 설정도 포함
            mock_settings.return_value.ollama_base_url = "http://localhost:11434"
            mock_settings.return_value.ollama_query_model = "gemma3:27b"
            mock_settings.return_value.ollama_translate_model = "gemma3:12b"
            return OllamaService()

    def _create_mock_response(self, json_data: dict, status_code: int = 200):
        """httpx.Response 모킹 헬퍼

        httpx.Response의 json()과 raise_for_status()는 동기 메서드이므로
        MagicMock을 사용해야 합니다.
        """
        from unittest.mock import MagicMock

        mock_response = MagicMock()
        mock_response.status_code = status_code
        mock_response.json.return_value = json_data
        mock_response.raise_for_status.return_value = None
        return mock_response

    @pytest.mark.asyncio
    async def test_generate_openai_format(self, openai_service):
        """OpenAI API 포맷으로 텍스트 생성 테스트"""
        # Mock OpenAI 응답
        response_data = {
            "choices": [
                {"message": {"content": "QUERY: cancer[tiab]\nEXPLANATION: 테스트 쿼리입니다."}}
            ]
        }
        mock_response = self._create_mock_response(response_data)

        # AsyncClient 컨텍스트 매니저 모킹
        mock_client = AsyncMock()
        mock_client.post.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None

        with patch("httpx.AsyncClient", return_value=mock_client):
            result = await openai_service._generate_openai("테스트 프롬프트")

            # 결과 확인
            assert "QUERY:" in result or "cancer" in result

            # API 호출 형식 확인
            mock_client.post.assert_called_once()
            call_args = mock_client.post.call_args
            # OpenAI 포맷 URL 확인
            assert "/v1/chat/completions" in str(call_args)

    @pytest.mark.asyncio
    async def test_generate_uses_correct_api_type(self, openai_service):
        """llm_api_type에 따라 올바른 API 호출 테스트"""
        response_data = {"choices": [{"message": {"content": "테스트 응답"}}]}
        mock_response = self._create_mock_response(response_data)

        # AsyncClient 컨텍스트 매니저 모킹
        mock_client = AsyncMock()
        mock_client.post.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None

        with patch("httpx.AsyncClient", return_value=mock_client):
            # _generate 메서드가 API 타입에 따라 분기해야 함
            result = await openai_service._generate("테스트 프롬프트", "gpt-oss-120b")

            # OpenAI API를 사용하는지 확인
            assert result == "테스트 응답"
            assert mock_client.post.called
            call_url = str(mock_client.post.call_args)
            # openai 타입이면 /v1/chat/completions 엔드포인트 사용
            assert "/v1/chat/completions" in call_url

    @pytest.mark.asyncio
    async def test_health_check_openai_format(self, openai_service):
        """OpenAI API 형식의 헬스 체크 테스트"""
        response_data = {"data": [{"id": "gpt-oss-120b"}]}
        mock_response = self._create_mock_response(response_data)

        # AsyncClient 컨텍스트 매니저 모킹
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None

        with patch("httpx.AsyncClient", return_value=mock_client):
            result = await openai_service.check_health()

            # 헬스 체크 성공
            assert result is True

            # OpenAI 형식의 /v1/models 엔드포인트 호출 확인
            mock_client.get.assert_called_once()
            call_url = str(mock_client.get.call_args)
            assert "/v1/models" in call_url


class TestOllamaServiceLegacy:
    """Ollama 레거시 API 포맷 테스트"""

    @pytest.fixture
    def ollama_service(self):
        """Ollama API 타입으로 설정된 서비스"""
        with patch("pubmed_subs.services.ollama_service.get_settings") as mock_settings:
            mock_settings.return_value.llm_base_url = "http://10.10.153.48:5100"
            mock_settings.return_value.llm_model = "gpt-oss-120b"
            mock_settings.return_value.llm_api_type = "ollama"  # Ollama 모드
            mock_settings.return_value.llm_timeout = 120.0
            mock_settings.return_value.llm_temperature = 0.3
            mock_settings.return_value.llm_max_tokens = 1024
            # 레거시 설정
            mock_settings.return_value.ollama_base_url = "http://localhost:11434"
            mock_settings.return_value.ollama_query_model = "gemma3:27b"
            mock_settings.return_value.ollama_translate_model = "gemma3:12b"
            return OllamaService()

    def _create_mock_response(self, json_data: dict, status_code: int = 200):
        """httpx.Response 모킹 헬퍼"""
        from unittest.mock import MagicMock

        mock_response = MagicMock()
        mock_response.status_code = status_code
        mock_response.json.return_value = json_data
        mock_response.raise_for_status.return_value = None
        return mock_response

    @pytest.mark.asyncio
    async def test_generate_ollama_format(self, ollama_service):
        """Ollama API 포맷으로 텍스트 생성 테스트"""
        response_data = {"response": "QUERY: cancer[tiab]\nEXPLANATION: 테스트 쿼리입니다."}
        mock_response = self._create_mock_response(response_data)

        # AsyncClient 컨텍스트 매니저 모킹
        mock_client = AsyncMock()
        mock_client.post.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None

        with patch("httpx.AsyncClient", return_value=mock_client):
            result = await ollama_service._generate_ollama("테스트 프롬프트", "gemma3:27b")

            # 결과 확인
            assert "QUERY:" in result or "cancer" in result

            # API 호출 형식 확인
            mock_client.post.assert_called_once()
            call_args = mock_client.post.call_args
            # Ollama 포맷 URL 확인
            assert "/api/generate" in str(call_args)

    @pytest.mark.asyncio
    async def test_generate_uses_ollama_api_type(self, ollama_service):
        """llm_api_type이 ollama일 때 Ollama API 호출 테스트"""
        response_data = {"response": "테스트 응답"}
        mock_response = self._create_mock_response(response_data)

        # AsyncClient 컨텍스트 매니저 모킹
        mock_client = AsyncMock()
        mock_client.post.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None

        with patch("httpx.AsyncClient", return_value=mock_client):
            result = await ollama_service._generate("테스트 프롬프트", "gemma3:27b")

            # Ollama API를 사용하는지 확인
            assert result == "테스트 응답"
            assert mock_client.post.called
            call_url = str(mock_client.post.call_args)
            # ollama 타입이면 /api/generate 엔드포인트 사용
            assert "/api/generate" in call_url

    @pytest.mark.asyncio
    async def test_health_check_ollama_format(self, ollama_service):
        """Ollama API 형식의 헬스 체크 테스트"""
        response_data = {"models": [{"name": "gemma3:27b"}]}
        mock_response = self._create_mock_response(response_data)

        # AsyncClient 컨텍스트 매니저 모킹
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None

        with patch("httpx.AsyncClient", return_value=mock_client):
            result = await ollama_service.check_health()

            # 헬스 체크 성공
            assert result is True

            # Ollama 형식의 /api/tags 엔드포인트 호출 확인
            mock_client.get.assert_called_once()
            call_url = str(mock_client.get.call_args)
            assert "/api/tags" in call_url


class TestPubMedService:
    """PubMed 서비스 테스트"""

    @pytest.fixture
    def service(self):
        return PubMedService()

    @pytest.mark.asyncio
    async def test_get_article_count(self, service):
        """논문 수 조회 테스트"""
        try:
            count = await service.get_article_count("cancer[tiab]")
            assert isinstance(count, int)
            assert count >= 0
        except RuntimeError as e:
            # API 오류 시 스킵 (네트워크 문제 또는 rate limit)
            pytest.skip(f"PubMed API 오류: {e}")

    @pytest.mark.asyncio
    async def test_search(self, service):
        """PubMed 검색 테스트"""
        try:
            pmids = await service.search(
                query="cancer[tiab]",
                max_results=5,
            )
            assert isinstance(pmids, list)
            assert len(pmids) <= 5
        except RuntimeError as e:
            pytest.skip(f"PubMed API 오류: {e}")

    @pytest.mark.asyncio
    async def test_fetch_articles(self, service):
        """논문 상세 정보 조회 테스트"""
        try:
            # 먼저 검색하여 PMID 획득
            pmids = await service.search(
                query="cancer[tiab]",
                max_results=2,
            )

            if pmids:
                articles = await service.fetch_articles(pmids)
                assert isinstance(articles, list)
                assert len(articles) > 0

                # 논문 정보 확인
                article = articles[0]
                assert article.pmid
                assert article.title
        except RuntimeError as e:
            pytest.skip(f"PubMed API 오류: {e}")

    @pytest.mark.asyncio
    async def test_search_with_exclude(self, service):
        """중복 제외 검색 테스트"""
        try:
            # 첫 번째 검색
            pmids = await service.search(query="diabetes[tiab]", max_results=3)

            if pmids:
                # 같은 쿼리로 검색하되 이전 결과 제외
                new_pmids = await service.search(
                    query="diabetes[tiab]",
                    max_results=3,
                    exclude_pmids=pmids,
                )
                # 제외된 PMID가 없어야 함
                for pmid in new_pmids:
                    assert pmid not in pmids
        except RuntimeError as e:
            pytest.skip(f"PubMed API 오류: {e}")


class TestConfig:
    """설정 테스트"""

    def test_get_settings(self):
        """설정 로드 테스트"""
        settings = get_settings()
        assert settings.app_name == "PubMed 자동 검색 시스템"
        assert settings.port == 8000
        assert settings.subscription_hour == 7

    def test_database_url(self):
        """데이터베이스 URL 설정 테스트"""
        settings = get_settings()
        assert "sqlite" in settings.database_url

    def test_ollama_settings(self):
        """Ollama 설정 테스트"""
        settings = get_settings()
        assert settings.ollama_base_url
        assert settings.ollama_query_model
        assert settings.ollama_translate_model

    def test_llm_settings(self):
        """새로운 LLM 설정 테스트"""
        settings = get_settings()
        # 새로운 llama.cpp 서버 설정
        assert hasattr(settings, "llm_base_url")
        assert hasattr(settings, "llm_model")
        assert hasattr(settings, "llm_api_type")
        assert hasattr(settings, "llm_timeout")
        assert hasattr(settings, "llm_temperature")
        assert hasattr(settings, "llm_max_tokens")

        # 기본값 확인
        assert settings.llm_base_url == "http://10.10.153.48:5100"
        assert settings.llm_model == "gpt-oss-120b"
        assert settings.llm_api_type in ["ollama", "openai"]
        assert settings.llm_timeout == 120.0
        assert settings.llm_temperature == 0.3
        assert settings.llm_max_tokens == 1024
