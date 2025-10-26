from typing import List, Dict, Any
from tools.search_tool import WebSearchClient
from tools.summarizer import Summarizer
import asyncio


class PrecedentRetrievalAgent:
    """
    Retrieves relevant legal precedents or related references from any source available online.
    """

    DEFAULT_LEGAL_SOURCES = [
        "indiankanoon.org",
        "judgments.ecourts.gov.in",
        "sci.gov.in",
        "hindi.judis.nic.in",
    ]

    def __init__(self) -> None:
        self.search = WebSearchClient()
        self.summarizer = Summarizer()

    async def _search_source(self, query: str, source: str, top_k: int) -> List[Dict[str, Any]]:
        q = f"{query} site:{source}"
        results = await self.search.search(q, top_k=top_k)
        return results or []

    async def _summarize_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        summary = await self.summarizer.summarize(
            url=result.get("url"),
            title=result.get("title", ""),
            snippet=result.get("snippet", "")
        )
        return {
            "title": result.get("title"),
            "url": result.get("url"),
            "summary": summary,
            "source": result.get("source", "search"),
        }

    async def search_precedents(
        self, query: str, jurisdiction: str = "India", top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Searches for legal precedents from legal and general sources.
        Returns top_k results even if only news/blog references are available.
        """
        all_results = []

        # Step 1: Search official legal sources first
        search_tasks = [self._search_source(query, src, top_k=top_k) for src in self.DEFAULT_LEGAL_SOURCES]
        search_results_list = await asyncio.gather(*search_tasks, return_exceptions=True)
        for results in search_results_list:
            if isinstance(results, Exception):
                continue
            all_results.extend(results)

        # Step 2: If no results, broaden to any source
        if not all_results:
            general_results = await self.search.search(f"Indian legal case: {query}", top_k=top_k*2)
            all_results.extend(general_results or [])

        # Step 3: Deduplicate by URL
        seen_urls = set()
        unique_results = []
        for r in all_results:
            url = r.get("url")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(r)

        if not unique_results:
            return []  # Nothing found anywhere

        # Step 4: Summarize top results concurrently
        summary_tasks = [self._summarize_result(r) for r in unique_results[:top_k*2]]
        summarized_results = await asyncio.gather(*summary_tasks, return_exceptions=True)
        final_results = [r for r in summarized_results if isinstance(r, dict)]

        # Limit to requested top_k
        return final_results[:top_k]
