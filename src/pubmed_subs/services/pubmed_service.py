"""PubMed API 서비스

NCBI E-utilities를 사용하여 PubMed 논문을 검색합니다.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Dict, List, Optional

from Bio import Entrez

from pubmed_subs.config import get_settings


@dataclass
class ArticleInfo:
    """논문 정보 데이터 클래스"""

    pmid: str
    title: str
    authors: str
    journal: str
    pub_date: str
    abstract: str
    doi: Optional[str]


class PubMedService:
    """PubMed API 서비스 클래스"""

    def __init__(self) -> None:
        self.settings = get_settings()
        Entrez.email = self.settings.entrez_email
        if self.settings.entrez_api_key:
            Entrez.api_key = self.settings.entrez_api_key

    async def search(
        self,
        query: str,
        max_results: Optional[int] = None,
        exclude_pmids: Optional[List[str]] = None,
    ) -> List[str]:
        """PubMed 검색을 수행하여 PMID 목록 반환

        Args:
            query: PubMed 검색 쿼리
            max_results: 최대 결과 수 (None이면 설정값 사용)
            exclude_pmids: 제외할 PMID 목록

        Returns:
            list[str]: PMID 목록
        """
        if max_results is None:
            max_results = self.settings.max_results_per_search

        # 비동기로 E-utilities 호출 (I/O 바운드)
        loop = asyncio.get_event_loop()
        handle = await loop.run_in_executor(
            None,
            lambda: Entrez.esearch(
                db="pubmed",
                term=query,
                retmax=max_results,
                sort="pub_date",  # 최신순 정렬
            ),
        )
        record = await loop.run_in_executor(None, Entrez.read, handle)
        handle.close()

        pmids = list(record.get("IdList", []))

        # 이미 검색한 논문 제외
        if exclude_pmids:
            pmids = [pmid for pmid in pmids if pmid not in exclude_pmids]

        return pmids

    async def fetch_articles(self, pmids: List[str]) -> List[ArticleInfo]:
        """PMID 목록으로 논문 상세 정보 조회

        Args:
            pmids: PMID 목록

        Returns:
            list[ArticleInfo]: 논문 정보 목록
        """
        if not pmids:
            return []

        loop = asyncio.get_event_loop()
        handle = await loop.run_in_executor(
            None,
            lambda: Entrez.efetch(
                db="pubmed",
                id=",".join(pmids),
                rettype="xml",
                retmode="xml",
            ),
        )
        records = await loop.run_in_executor(None, Entrez.read, handle)
        handle.close()

        articles = []
        for article in records.get("PubmedArticle", []):
            article_info = self._parse_article(article)
            if article_info:
                articles.append(article_info)

        return articles

    def _parse_article(self, article: Dict) -> Optional[ArticleInfo]:
        """PubMed XML 응답에서 논문 정보 추출"""
        try:
            medline = article.get("MedlineCitation", {})
            article_data = medline.get("Article", {})

            # PMID
            pmid = str(medline.get("PMID", ""))
            if not pmid:
                return None

            # 제목
            title = str(article_data.get("ArticleTitle", "제목 없음"))

            # 저자
            authors = []
            author_list = article_data.get("AuthorList", [])
            for author in author_list[:5]:  # 최대 5명까지
                last_name = author.get("LastName", "")
                fore_name = author.get("ForeName", "")
                if last_name:
                    authors.append(f"{last_name} {fore_name}".strip())
            if len(author_list) > 5:
                authors.append("외")
            authors_str = ", ".join(authors) if authors else "저자 정보 없음"

            # 저널 정보
            journal = article_data.get("Journal", {})
            journal_title = journal.get("Title", "")
            journal_issue = journal.get("JournalIssue", {})
            volume = journal_issue.get("Volume", "")
            issue = journal_issue.get("Issue", "")
            journal_str = journal_title
            if volume:
                journal_str += f" {volume}"
                if issue:
                    journal_str += f"({issue})"

            # 출판 날짜
            pub_date_dict = journal_issue.get("PubDate", {})
            year = pub_date_dict.get("Year", "")
            month = pub_date_dict.get("Month", "")
            pub_date = f"{year}"
            if month:
                pub_date += f" {month}"

            # 초록
            abstract_parts = article_data.get("Abstract", {}).get("AbstractText", [])
            if isinstance(abstract_parts, list):
                abstract = " ".join(str(part) for part in abstract_parts)
            else:
                abstract = str(abstract_parts) if abstract_parts else ""

            # DOI
            doi = None
            article_id_list = article.get("PubmedData", {}).get("ArticleIdList", [])
            for article_id in article_id_list:
                if hasattr(article_id, "attributes"):
                    if article_id.attributes.get("IdType") == "doi":
                        doi = str(article_id)
                        break

            return ArticleInfo(
                pmid=pmid,
                title=title,
                authors=authors_str,
                journal=journal_str,
                pub_date=pub_date,
                abstract=abstract,
                doi=doi,
            )

        except Exception:
            return None

    async def get_article_count(self, query: str) -> int:
        """검색 결과 총 개수 조회"""
        loop = asyncio.get_event_loop()
        handle = await loop.run_in_executor(
            None,
            lambda: Entrez.esearch(db="pubmed", term=query, retmax=0),
        )
        record = await loop.run_in_executor(None, Entrez.read, handle)
        handle.close()
        return int(record.get("Count", 0))
