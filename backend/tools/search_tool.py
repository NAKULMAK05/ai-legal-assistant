import os
from typing import List, Dict, Any
import httpx


class WebSearchClient:
    def __init__(self) -> None:
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        self.bing_key = os.getenv("BING_SEARCH_API_KEY")

    async def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        # Prefer Tavily if configured
        if self.tavily_key:
            results = await self._tavily(query, top_k)
            if results:
                return results
        # Fallback to Bing
        if self.bing_key:
            results = await self._bing(query, top_k)
            if results:
                return results
        return []

    async def _tavily(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": self.tavily_key,
            "query": query,
            "search_depth": "basic",
            "include_answer": False,
            "include_raw_content": False,
            "max_results": max(1, min(top_k, 10)),
        }
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code >= 400:
                    return []
                data = resp.json()
                results = data.get("results", [])
                out: List[Dict[str, Any]] = []
                for r in results:
                    out.append({
                        "title": r.get("title"),
                        "url": r.get("url"),
                        "snippet": r.get("content") or r.get("snippet"),
                        "source": "tavily",
                    })
                return out[:top_k]
        except Exception:
            return []

    async def _bing(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        endpoint = "https://api.bing.microsoft.com/v7.0/search"
        headers = {"Ocp-Apim-Subscription-Key": self.bing_key}
        params = {"q": query, "count": max(1, min(top_k, 10)), "textDecorations": False, "textFormat": "Raw"}
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.get(endpoint, headers=headers, params=params)
                if resp.status_code >= 400:
                    return []
                data = resp.json()
                web = data.get("webPages", {}).get("value", [])
                out: List[Dict[str, Any]] = []
                for r in web:
                    out.append({
                        "title": r.get("name"),
                        "url": r.get("url"),
                        "snippet": r.get("snippet"),
                        "source": "bing",
                    })
                return out[:top_k]
        except Exception:
            return []
