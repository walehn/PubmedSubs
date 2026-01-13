"""FastAPI 애플리케이션 진입점"""

from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from pubmed_subs.api.routes import router
from pubmed_subs.config import get_settings
from pubmed_subs.models.database import init_db
from pubmed_subs.services.scheduler_service import SchedulerService

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# 스케줄러 서비스
scheduler_service = SchedulerService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 수명 주기 관리"""
    # 시작 시
    logger.info("애플리케이션 시작 중...")

    # 데이터베이스 초기화
    await init_db()
    logger.info("데이터베이스 초기화 완료")

    # 스케줄러 시작
    scheduler_service.start()

    yield

    # 종료 시
    logger.info("애플리케이션 종료 중...")
    scheduler_service.stop()


def create_app() -> FastAPI:
    """FastAPI 애플리케이션 생성"""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description="PubMed 자동 검색 및 구독 시스템",
        version="0.1.0",
        lifespan=lifespan,
    )

    # 정적 파일 서빙
    app.mount("/static", StaticFiles(directory="src/pubmed_subs/static"), name="static")

    # 라우터 등록
    app.include_router(router)

    return app


# 애플리케이션 인스턴스
app = create_app()


def main():
    """CLI 진입점"""
    settings = get_settings()
    uvicorn.run(
        "pubmed_subs.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )


if __name__ == "__main__":
    main()
