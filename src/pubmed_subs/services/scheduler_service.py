"""스케줄러 서비스

APScheduler를 사용하여 정기 구독 실행을 관리합니다.
"""

from __future__ import annotations

import logging
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from pubmed_subs.config import get_settings
from pubmed_subs.models.database import async_session_maker
from pubmed_subs.models.subscription import Article, SearchHistory, Subscription

from .email_service import EmailService
from .ollama_service import OllamaService
from .pubmed_service import PubMedService

logger = logging.getLogger(__name__)


class SchedulerService:
    """구독 실행 스케줄러 서비스"""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.scheduler = AsyncIOScheduler()
        self.pubmed_service = PubMedService()
        self.ollama_service = OllamaService()
        self.email_service = EmailService()

    def start(self) -> None:
        """스케줄러 시작"""
        # 매일 지정된 시간에 구독 실행
        trigger = CronTrigger(
            hour=self.settings.subscription_hour,
            minute=self.settings.subscription_minute,
        )
        self.scheduler.add_job(
            self.run_all_subscriptions,
            trigger=trigger,
            id="daily_subscription",
            replace_existing=True,
        )
        self.scheduler.start()
        logger.info(
            f"스케줄러 시작: 매일 {self.settings.subscription_hour}:{self.settings.subscription_minute:02d}에 구독 실행"
        )

    def stop(self) -> None:
        """스케줄러 정지"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("스케줄러 정지됨")

    async def run_all_subscriptions(self) -> None:
        """모든 활성 구독 실행"""
        logger.info("정기 구독 실행 시작")

        async with async_session_maker() as session:
            # 활성 구독 조회
            result = await session.execute(
                select(Subscription).where(Subscription.is_active == True)
            )
            subscriptions = result.scalars().all()

            for subscription in subscriptions:
                try:
                    await self.run_subscription(session, subscription)
                except Exception as e:
                    logger.error(f"구독 실행 실패 [{subscription.name}]: {e}")

        logger.info("정기 구독 실행 완료")

    async def run_subscription(
        self,
        session: AsyncSession,
        subscription: Subscription,
    ) -> list[Article]:
        """단일 구독 실행

        Args:
            session: 데이터베이스 세션
            subscription: 구독 정보

        Returns:
            list[Article]: 새로 검색된 논문 목록
        """
        logger.info(f"구독 실행: {subscription.name}")

        # 이미 검색한 PMID 조회
        history_result = await session.execute(
            select(SearchHistory.pmid).where(
                SearchHistory.subscription_id == subscription.id
            )
        )
        existing_pmids = [row[0] for row in history_result.fetchall()]

        # PubMed 검색
        new_pmids = await self.pubmed_service.search(
            query=subscription.pubmed_query,
            exclude_pmids=existing_pmids,
        )

        if not new_pmids:
            logger.info(f"새 논문 없음: {subscription.name}")
            subscription.last_run_at = datetime.utcnow()
            await session.commit()
            return []

        # 논문 상세 정보 조회
        article_infos = await self.pubmed_service.fetch_articles(new_pmids)

        # 논문 저장 및 번역
        new_articles: list[Article] = []
        for info in article_infos:
            # 한글 요약 생성
            translation = await self.ollama_service.translate_abstract(info.abstract)

            # 구조화된 요약 생성
            abstract_ko = translation.summary
            if translation.method:
                abstract_ko += f"\n\n【방법】{translation.method}"
            if translation.result:
                abstract_ko += f"\n\n【결과】{translation.result}"
            if translation.conclusion:
                abstract_ko += f"\n\n【결론】{translation.conclusion}"

            # 논문 저장
            article = Article(
                subscription_id=subscription.id,
                pmid=info.pmid,
                title=info.title,
                authors=info.authors,
                journal=info.journal,
                pub_date=info.pub_date,
                abstract_en=info.abstract,
                abstract_ko=abstract_ko,
                doi=info.doi,
                url=f"https://pubmed.ncbi.nlm.nih.gov/{info.pmid}/",
            )
            session.add(article)
            new_articles.append(article)

            # 검색 이력 저장
            history = SearchHistory(
                subscription_id=subscription.id,
                pmid=info.pmid,
            )
            session.add(history)

        # 이메일 발송
        if new_articles:
            await self.email_service.send_articles(
                to_email=subscription.email,
                subscription_name=subscription.name,
                articles=new_articles,
            )
            logger.info(f"이메일 발송 완료: {subscription.name} - {len(new_articles)}건")

        # 구독 마지막 실행 시간 업데이트
        subscription.last_run_at = datetime.utcnow()
        await session.commit()

        return new_articles

    async def run_subscription_by_id(self, subscription_id: int) -> list[Article]:
        """ID로 구독 실행 (즉시 실행)"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Subscription).where(Subscription.id == subscription_id)
            )
            subscription = result.scalar_one_or_none()

            if not subscription:
                raise ValueError(f"구독을 찾을 수 없습니다: {subscription_id}")

            return await self.run_subscription(session, subscription)
