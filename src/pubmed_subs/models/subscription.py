"""구독 및 논문 관련 데이터베이스 모델"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Subscription(Base):
    """구독 정보 모델

    사용자의 검색 구독 정보를 저장합니다.
    """

    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, comment="구독 이름")
    email: Mapped[str] = mapped_column(String(200), nullable=False, comment="수신 이메일 주소")
    natural_query: Mapped[str] = mapped_column(
        Text, nullable=False, comment="사용자가 입력한 자연어 검색 요청"
    )
    pubmed_query: Mapped[str] = mapped_column(
        Text, nullable=False, comment="생성된 PubMed 검색 쿼리"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, comment="구독 활성화 여부"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    last_run_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True, comment="마지막 실행 시간"
    )

    # 관계 설정
    articles: Mapped[List["Article"]] = relationship(
        "Article", back_populates="subscription", cascade="all, delete-orphan"
    )


class SearchHistory(Base):
    """검색 이력 모델

    이미 검색한 PubMed ID를 저장하여 중복 알림을 방지합니다.
    """

    __tablename__ = "search_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subscription_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("subscriptions.id", ondelete="CASCADE"), nullable=False
    )
    pmid: Mapped[str] = mapped_column(
        String(20), nullable=False, index=True, comment="PubMed ID"
    )
    searched_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )


class Article(Base):
    """논문 정보 모델

    검색된 논문의 상세 정보와 번역된 요약을 저장합니다.
    """

    __tablename__ = "articles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subscription_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("subscriptions.id", ondelete="CASCADE"), nullable=False
    )
    pmid: Mapped[str] = mapped_column(
        String(20), nullable=False, index=True, comment="PubMed ID"
    )
    title: Mapped[str] = mapped_column(Text, nullable=False, comment="논문 제목")
    authors: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="저자 목록")
    journal: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, comment="저널명"
    )
    pub_date: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True, comment="출판 날짜"
    )
    abstract_en: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="영문 초록"
    )
    abstract_ko: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="한글 요약"
    )
    doi: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True, comment="DOI"
    )
    url: Mapped[str] = mapped_column(String(500), nullable=False, comment="PubMed URL")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # 관계 설정
    subscription: Mapped["Subscription"] = relationship(
        "Subscription", back_populates="articles"
    )

    @property
    def pubmed_url(self) -> str:
        """PubMed 논문 URL 생성"""
        return f"https://pubmed.ncbi.nlm.nih.gov/{self.pmid}/"
