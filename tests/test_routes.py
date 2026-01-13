"""API 라우트 테스트

SPEC-BUTTON-FORM-001: Form 버튼을 AJAX로 변환
- Cancel, Activate, Delete 엔드포인트의 JSON 응답 테스트
- Accept 헤더 기반 응답 형식 분기 테스트
"""

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from pubmed_subs.models.database import Base, get_db
from pubmed_subs.models.subscription import Subscription

# 테스트용 인메모리 데이터베이스 엔진
test_engine = create_async_engine(
    "sqlite+aiosqlite:///:memory:",
    echo=False,
    future=True,
)

# 테스트용 세션 팩토리
test_async_session = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def override_get_db():
    """테스트용 데이터베이스 세션 의존성 오버라이드"""
    async with test_async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@pytest.fixture(autouse=True)
async def setup_database():
    """테스트 전후 데이터베이스 초기화"""
    # 테이블 생성
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # 테이블 삭제
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session():
    """테스트용 데이터베이스 세션"""
    async with test_async_session() as session:
        yield session


@pytest.fixture
async def sample_subscription(db_session: AsyncSession):
    """테스트용 샘플 구독 생성"""
    subscription = Subscription(
        name="테스트 구독",
        email="test@example.com",
        natural_query="AI 연구 논문",
        pubmed_query="artificial intelligence[tiab]",
        is_active=True,
    )
    db_session.add(subscription)
    await db_session.commit()
    await db_session.refresh(subscription)
    return subscription


@pytest.fixture
async def inactive_subscription(db_session: AsyncSession):
    """테스트용 비활성 구독 생성"""
    subscription = Subscription(
        name="비활성 구독",
        email="inactive@example.com",
        natural_query="비활성 테스트",
        pubmed_query="test[tiab]",
        is_active=False,
    )
    db_session.add(subscription)
    await db_session.commit()
    await db_session.refresh(subscription)
    return subscription


@pytest.fixture
async def client():
    """테스트용 HTTP 클라이언트"""
    from pubmed_subs.main import create_app

    app = create_app()
    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


class TestCancelSubscription:
    """구독 취소(비활성화) 엔드포인트 테스트"""

    @pytest.mark.asyncio
    async def test_cancel_returns_json_with_accept_header(
        self, client: AsyncClient, sample_subscription: Subscription
    ):
        """Accept: application/json 헤더로 요청 시 JSON 응답 반환"""
        response = await client.post(
            f"/cancel/{sample_subscription.id}", headers={"Accept": "application/json"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "message" in data
        assert "비활성화" in data["message"]

    @pytest.mark.asyncio
    async def test_cancel_returns_redirect_without_accept_header(
        self, client: AsyncClient, sample_subscription: Subscription
    ):
        """Accept 헤더 없이 요청 시 리다이렉트 응답 반환"""
        response = await client.post(f"/cancel/{sample_subscription.id}", follow_redirects=False)

        assert response.status_code == 303
        assert response.headers["location"] == "/"

    @pytest.mark.asyncio
    async def test_cancel_not_found(self, client: AsyncClient):
        """존재하지 않는 구독 취소 시 404 에러"""
        response = await client.post("/cancel/99999", headers={"Accept": "application/json"})

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_cancel_updates_subscription_status(
        self,
        client: AsyncClient,
        sample_subscription: Subscription,
        db_session: AsyncSession,
    ):
        """구독 취소 시 is_active가 False로 변경됨"""
        # 취소 요청
        response = await client.post(
            f"/cancel/{sample_subscription.id}", headers={"Accept": "application/json"}
        )

        assert response.status_code == 200

        # DB에서 확인 (새 세션 사용)
        async with test_async_session() as new_session:
            result = await new_session.execute(
                select(Subscription).where(Subscription.id == sample_subscription.id)
            )
            updated_sub = result.scalar_one()
            assert updated_sub.is_active is False


class TestActivateSubscription:
    """구독 활성화 엔드포인트 테스트"""

    @pytest.mark.asyncio
    async def test_activate_returns_json_with_accept_header(
        self, client: AsyncClient, inactive_subscription: Subscription
    ):
        """Accept: application/json 헤더로 요청 시 JSON 응답 반환"""
        response = await client.post(
            f"/activate/{inactive_subscription.id}",
            headers={"Accept": "application/json"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "message" in data
        assert "활성화" in data["message"]

    @pytest.mark.asyncio
    async def test_activate_returns_redirect_without_accept_header(
        self, client: AsyncClient, inactive_subscription: Subscription
    ):
        """Accept 헤더 없이 요청 시 리다이렉트 응답 반환"""
        response = await client.post(
            f"/activate/{inactive_subscription.id}", follow_redirects=False
        )

        assert response.status_code == 303
        assert response.headers["location"] == "/"

    @pytest.mark.asyncio
    async def test_activate_not_found(self, client: AsyncClient):
        """존재하지 않는 구독 활성화 시 404 에러"""
        response = await client.post("/activate/99999", headers={"Accept": "application/json"})

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_activate_updates_subscription_status(
        self, client: AsyncClient, inactive_subscription: Subscription
    ):
        """구독 활성화 시 is_active가 True로 변경됨"""
        # 활성화 요청
        response = await client.post(
            f"/activate/{inactive_subscription.id}",
            headers={"Accept": "application/json"},
        )

        assert response.status_code == 200

        # DB에서 확인 (새 세션 사용)
        async with test_async_session() as new_session:
            result = await new_session.execute(
                select(Subscription).where(Subscription.id == inactive_subscription.id)
            )
            updated_sub = result.scalar_one()
            assert updated_sub.is_active is True


class TestDeleteSubscription:
    """구독 삭제 엔드포인트 테스트"""

    @pytest.mark.asyncio
    async def test_delete_returns_json_with_accept_header(
        self, client: AsyncClient, sample_subscription: Subscription
    ):
        """Accept: application/json 헤더로 요청 시 JSON 응답 반환"""
        response = await client.post(
            f"/delete/{sample_subscription.id}", headers={"Accept": "application/json"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "message" in data
        assert "삭제" in data["message"]

    @pytest.mark.asyncio
    async def test_delete_returns_redirect_without_accept_header(
        self, client: AsyncClient, sample_subscription: Subscription
    ):
        """Accept 헤더 없이 요청 시 리다이렉트 응답 반환"""
        response = await client.post(f"/delete/{sample_subscription.id}", follow_redirects=False)

        assert response.status_code == 303
        assert response.headers["location"] == "/"

    @pytest.mark.asyncio
    async def test_delete_not_found(self, client: AsyncClient):
        """존재하지 않는 구독 삭제 시 404 에러"""
        response = await client.post("/delete/99999", headers={"Accept": "application/json"})

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_removes_subscription_from_database(
        self, client: AsyncClient, sample_subscription: Subscription
    ):
        """구독 삭제 시 데이터베이스에서 완전히 제거됨"""
        subscription_id = sample_subscription.id

        # 삭제 요청
        response = await client.post(
            f"/delete/{subscription_id}", headers={"Accept": "application/json"}
        )

        assert response.status_code == 200

        # DB에서 확인 (새 세션 사용)
        async with test_async_session() as new_session:
            result = await new_session.execute(
                select(Subscription).where(Subscription.id == subscription_id)
            )
            deleted_sub = result.scalar_one_or_none()
            assert deleted_sub is None


class TestAcceptHeaderBehavior:
    """Accept 헤더에 따른 응답 형식 분기 테스트"""

    @pytest.mark.asyncio
    async def test_json_response_content_type(
        self, client: AsyncClient, sample_subscription: Subscription
    ):
        """JSON 응답 시 Content-Type이 application/json"""
        response = await client.post(
            f"/cancel/{sample_subscription.id}", headers={"Accept": "application/json"}
        )

        assert response.status_code == 200
        assert "application/json" in response.headers["content-type"]

    @pytest.mark.asyncio
    async def test_html_accept_header_returns_redirect(
        self, client: AsyncClient, inactive_subscription: Subscription
    ):
        """Accept: text/html 헤더로 요청 시 리다이렉트"""
        response = await client.post(
            f"/activate/{inactive_subscription.id}",
            headers={"Accept": "text/html"},
            follow_redirects=False,
        )

        assert response.status_code == 303


class TestSendEmailOnce:
    """일회성 이메일 발송 엔드포인트 테스트 (SPEC-EMAIL-BUTTON-001)"""

    @pytest.mark.asyncio
    async def test_send_email_success(self, client: AsyncClient, mocker):
        """이메일 발송 성공 테스트"""
        # PubMed 서비스 모킹
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.search",
            return_value=["12345678"],
        )
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.fetch_articles",
            return_value=[
                mocker.Mock(
                    pmid="12345678",
                    title="Test Article",
                    authors="Kim J, Lee S",
                    journal="Test Journal",
                    pub_date="2024-01",
                    abstract="Test abstract content",
                    doi="10.1000/test",
                )
            ],
        )

        # Ollama 서비스 모킹
        mocker.patch(
            "pubmed_subs.api.routes.ollama_service.translate_abstract",
            return_value=mocker.Mock(
                summary="테스트 요약",
                method="테스트 방법",
                result="테스트 결과",
                conclusion="테스트 결론",
            ),
        )

        # EmailService 모킹 (함수 내부 import이므로 원본 모듈 경로 사용)
        mocker.patch(
            "pubmed_subs.services.email_service.EmailService.send_articles",
            return_value=True,
        )

        # 요청 실행
        response = await client.post(
            "/send-email-once",
            data={
                "pubmed_query": "test[tiab]",
                "email": "test@example.com",
            },
            headers={"Accept": "application/json"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["email_sent"] is True
        assert "articles" in data

    @pytest.mark.asyncio
    async def test_send_email_invalid_email_format(self, client: AsyncClient):
        """유효하지 않은 이메일 형식 테스트"""
        response = await client.post(
            "/send-email-once",
            data={
                "pubmed_query": "test[tiab]",
                "email": "invalid-email",  # @ 없음
            },
            headers={"Accept": "application/json"},
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_send_email_empty_query(self, client: AsyncClient):
        """빈 쿼리 에러 테스트"""
        response = await client.post(
            "/send-email-once",
            data={
                "pubmed_query": "",
                "email": "test@example.com",
            },
            headers={"Accept": "application/json"},
        )

        # FastAPI Form 필드 누락으로 422 에러
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_send_email_json_response_format(self, client: AsyncClient, mocker):
        """JSON 응답 형식 테스트"""
        # PubMed 서비스 모킹 - 결과 없음
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.search",
            return_value=[],
        )

        response = await client.post(
            "/send-email-once",
            data={
                "pubmed_query": "nonexistent[tiab]",
                "email": "test@example.com",
            },
            headers={"Accept": "application/json"},
        )

        assert response.status_code == 200
        data = response.json()
        assert "success" in data
        assert "message" in data
        assert "articles" in data
        assert "email_sent" in data

    @pytest.mark.asyncio
    async def test_send_email_no_subscription_created(
        self, client: AsyncClient, db_session: AsyncSession, mocker
    ):
        """구독이 생성되지 않음을 확인"""
        # PubMed 서비스 모킹
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.search",
            return_value=["12345678"],
        )
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.fetch_articles",
            return_value=[
                mocker.Mock(
                    pmid="12345678",
                    title="Test Article",
                    authors="Kim J",
                    journal="Test Journal",
                    pub_date="2024-01",
                    abstract="Test abstract",
                    doi=None,
                )
            ],
        )
        mocker.patch(
            "pubmed_subs.api.routes.ollama_service.translate_abstract",
            return_value=mocker.Mock(
                summary="요약",
                method=None,
                result=None,
                conclusion=None,
            ),
        )
        mocker.patch(
            "pubmed_subs.services.email_service.EmailService.send_articles",
            return_value=True,
        )

        # 요청 전 구독 수 확인
        result_before = await db_session.execute(select(Subscription))
        count_before = len(result_before.scalars().all())

        # 요청 실행
        await client.post(
            "/send-email-once",
            data={
                "pubmed_query": "test[tiab]",
                "email": "test@example.com",
            },
            headers={"Accept": "application/json"},
        )

        # 요청 후 구독 수 확인 - 변화 없어야 함
        async with test_async_session() as new_session:
            result_after = await new_session.execute(select(Subscription))
            count_after = len(result_after.scalars().all())

        assert count_before == count_after


class TestDownloadResults:
    """HTML 다운로드 엔드포인트 테스트 (SPEC-OUTPUT-FORMAT-001)"""

    @pytest.mark.asyncio
    async def test_download_invalid_session_id(self, client: AsyncClient):
        """유효하지 않은 세션 ID 요청 시 400 에러"""
        response = await client.get("/download-results/invalid-id")
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_download_not_found_session_id(self, client: AsyncClient):
        """존재하지 않는 세션 ID 요청 시 404 에러"""
        import uuid

        fake_session_id = str(uuid.uuid4())
        response = await client.get(f"/download-results/{fake_session_id}")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_search_once_returns_session_id(self, client: AsyncClient, mocker):
        """검색 결과가 있을 때 session_id가 반환됨"""
        # PubMed 서비스 모킹
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.search",
            return_value=["12345678"],
        )
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.fetch_articles",
            return_value=[
                mocker.Mock(
                    pmid="12345678",
                    title="Test Article",
                    authors="Kim J",
                    journal="Test Journal",
                    pub_date="2024-01",
                    abstract="Test abstract",
                    doi="10.1000/test",
                )
            ],
        )
        mocker.patch(
            "pubmed_subs.api.routes.ollama_service.translate_abstract",
            return_value=mocker.Mock(
                summary="테스트 요약",
                method="테스트 방법",
                result="테스트 결과",
                conclusion="테스트 결론",
            ),
        )

        response = await client.post(
            "/search-once",
            data={"pubmed_query": "test[tiab]"},
            headers={"Accept": "application/json"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "session_id" in data
        assert data["session_id"] is not None

    @pytest.mark.asyncio
    async def test_download_after_search(self, client: AsyncClient, mocker):
        """검색 후 다운로드 성공 테스트"""
        # PubMed 서비스 모킹
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.search",
            return_value=["12345678"],
        )
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.fetch_articles",
            return_value=[
                mocker.Mock(
                    pmid="12345678",
                    title="Test Article",
                    authors="Kim J",
                    journal="Test Journal",
                    pub_date="2024-01",
                    abstract="Test abstract",
                    doi="10.1000/test",
                )
            ],
        )
        mocker.patch(
            "pubmed_subs.api.routes.ollama_service.translate_abstract",
            return_value=mocker.Mock(
                summary="테스트 요약",
                method="테스트 방법",
                result="테스트 결과",
                conclusion="테스트 결론",
            ),
        )

        # 검색 실행
        search_response = await client.post(
            "/search-once",
            data={"pubmed_query": "test[tiab]"},
            headers={"Accept": "application/json"},
        )
        session_id = search_response.json()["session_id"]

        # 다운로드 실행
        download_response = await client.get(f"/download-results/{session_id}")

        assert download_response.status_code == 200
        assert "text/html" in download_response.headers["content-type"]
        assert "attachment" in download_response.headers["content-disposition"]
        assert "PubMed_Results_" in download_response.headers["content-disposition"]


class TestSendCachedEmail:
    """캐시된 결과 이메일 발송 테스트 (SPEC-OUTPUT-FORMAT-001: Milestone 3)"""

    @pytest.mark.asyncio
    async def test_send_cached_email_invalid_session_id(self, client: AsyncClient):
        """유효하지 않은 세션 ID 요청 시 400 에러"""
        response = await client.post(
            "/send-cached-email/invalid-id",
            data={"email": "test@example.com"},
        )
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_send_cached_email_not_found_session_id(self, client: AsyncClient):
        """존재하지 않는 세션 ID 요청 시 404 에러"""
        import uuid

        fake_session_id = str(uuid.uuid4())
        response = await client.post(
            f"/send-cached-email/{fake_session_id}",
            data={"email": "test@example.com"},
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_send_cached_email_invalid_email_format(self, client: AsyncClient, mocker):
        """유효하지 않은 이메일 형식 테스트"""
        # 검색 먼저 실행하여 세션 생성
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.search",
            return_value=["12345678"],
        )
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.fetch_articles",
            return_value=[
                mocker.Mock(
                    pmid="12345678",
                    title="Test Article",
                    authors="Kim J",
                    journal="Test Journal",
                    pub_date="2024-01",
                    abstract="Test abstract",
                    doi="10.1000/test",
                )
            ],
        )
        mocker.patch(
            "pubmed_subs.api.routes.ollama_service.translate_abstract",
            return_value=mocker.Mock(
                summary="테스트 요약",
                method=None,
                result=None,
                conclusion=None,
            ),
        )

        # 검색 실행
        search_response = await client.post(
            "/search-once",
            data={"pubmed_query": "test[tiab]"},
            headers={"Accept": "application/json"},
        )
        session_id = search_response.json()["session_id"]

        # 잘못된 이메일로 발송 시도
        response = await client.post(
            f"/send-cached-email/{session_id}",
            data={"email": "invalid-email"},  # @ 없음
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_send_cached_email_success(self, client: AsyncClient, mocker):
        """캐시된 결과로 이메일 발송 성공 테스트"""
        # 검색 먼저 실행하여 세션 생성
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.search",
            return_value=["12345678"],
        )
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.fetch_articles",
            return_value=[
                mocker.Mock(
                    pmid="12345678",
                    title="Test Article",
                    authors="Kim J",
                    journal="Test Journal",
                    pub_date="2024-01",
                    abstract="Test abstract",
                    doi="10.1000/test",
                )
            ],
        )
        mocker.patch(
            "pubmed_subs.api.routes.ollama_service.translate_abstract",
            return_value=mocker.Mock(
                summary="테스트 요약",
                method="테스트 방법",
                result="테스트 결과",
                conclusion="테스트 결론",
            ),
        )

        # 검색 실행
        search_response = await client.post(
            "/search-once",
            data={"pubmed_query": "test[tiab]"},
            headers={"Accept": "application/json"},
        )
        session_id = search_response.json()["session_id"]

        # EmailService 모킹
        mocker.patch(
            "pubmed_subs.services.email_service.EmailService.send_articles",
            return_value=True,
        )

        # 캐시된 결과로 이메일 발송
        response = await client.post(
            f"/send-cached-email/{session_id}",
            data={"email": "test@example.com"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["email_sent"] is True
        assert data["article_count"] == 1

    @pytest.mark.asyncio
    async def test_send_cached_email_no_duplicate_search(self, client: AsyncClient, mocker):
        """캐시 사용 시 검색이 다시 호출되지 않음을 확인"""
        # 검색 서비스 모킹 (호출 횟수 추적)
        search_mock = mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.search",
            return_value=["12345678"],
        )
        mocker.patch(
            "pubmed_subs.api.routes.pubmed_service.fetch_articles",
            return_value=[
                mocker.Mock(
                    pmid="12345678",
                    title="Test Article",
                    authors="Kim J",
                    journal="Test Journal",
                    pub_date="2024-01",
                    abstract="Test abstract",
                    doi="10.1000/test",
                )
            ],
        )
        translate_mock = mocker.patch(
            "pubmed_subs.api.routes.ollama_service.translate_abstract",
            return_value=mocker.Mock(
                summary="테스트 요약",
                method=None,
                result=None,
                conclusion=None,
            ),
        )

        # 검색 실행 (1회)
        search_response = await client.post(
            "/search-once",
            data={"pubmed_query": "test[tiab]"},
            headers={"Accept": "application/json"},
        )
        session_id = search_response.json()["session_id"]

        # 검색과 번역이 각각 1회 호출됨
        assert search_mock.call_count == 1
        assert translate_mock.call_count == 1

        # EmailService 모킹
        mocker.patch(
            "pubmed_subs.services.email_service.EmailService.send_articles",
            return_value=True,
        )

        # 캐시된 결과로 이메일 발송 (검색/번역 호출 없음)
        await client.post(
            f"/send-cached-email/{session_id}",
            data={"email": "test@example.com"},
        )

        # 검색과 번역은 여전히 1회만 호출됨 (캐시 사용)
        assert search_mock.call_count == 1
        assert translate_mock.call_count == 1
