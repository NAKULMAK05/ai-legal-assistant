from typing import List, Dict, Any
import os
import re
from tools.sqlite_tool import IPCSqliteClient


KEYWORD_TO_SECTIONS: Dict[str, List[str]] = {
    "defamation": ["499", "500"],
    "defamatory": ["499", "500"],
    "trespass": ["441", "447"],
    "criminal trespass": ["441", "447"],
    "mischief": ["425", "427"],
    "cheating": ["415", "420"],
    "theft": ["378", "379"],
    "assault": ["351", "352"],
    "hurt": ["319", "323"],
    "grievous hurt": ["320", "325"],
    "criminal intimidation": ["503", "506"],
    "forgery": ["463", "465"],
    "house-trespass": ["442", "448"],
}

STOPWORDS = {
    "the","and","for","with","into","from","under","onto","about","over","after","before","into","onto","this","that","those","these","was","were","is","are","am","to","of","in","on","by","as","an","a","at","it","its","their","his","her","him","she","he","they","them","be","been","being","or"
}


class StatuteRetrievalAgent:
    def __init__(self) -> None:
        self.db = IPCSqliteClient()

    async def _ensure_ingested(self) -> None:
        if self.db.count() > 0:
            return
        candidates = [
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "ipc_sections.csv")),
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data", "ipc_sections.csv")),
        ]
        for path in candidates:
            if os.path.exists(path):
                try:
                    from scripts.ingest_ipc import ingest_csv
                    await ingest_csv(path)
                    return
                except Exception:
                    continue

    def _heuristic_sections(self, text: str) -> List[Dict[str, Any]]:
        text_l = text.lower()
        seen: set[str] = set()
        hits: List[Dict[str, Any]] = []
        for kw, secs in KEYWORD_TO_SECTIONS.items():
            if kw in text_l:
                for sec in secs:
                    if sec in seen:
                        continue
                    row = self.db.get_section(sec)
                    if row:
                        hits.append(row)
                        seen.add(sec)
        for sec in set(re.findall(r"\b(\d+[A-Z]?)\b", text)):
            if sec in seen:
                continue
            row = self.db.get_section(sec)
            if row:
                hits.append(row)
                seen.add(sec)
        return hits

    def _token_search(self, text: str, top_k: int) -> List[Dict[str, Any]]:
        text_l = re.sub(r"[^a-z0-9\s]", " ", text.lower())
        tokens = [t for t in text_l.split() if len(t) >= 4 and t not in STOPWORDS]
        unique = []
        seen = set()
        for t in tokens:
            if t in seen:
                continue
            seen.add(t)
            unique.append(t)
        results: List[Dict[str, Any]] = []
        seen_sections: set[str] = set()
        for tok in unique[:40]:  # limit queries to keep it fast
            rows = self.db.search(query=tok, limit=3)
            for r in rows:
                sec = r.get("section")
                if not sec or sec in seen_sections:
                    continue
                seen_sections.add(sec)
                results.append(r)
                if len(results) >= top_k:
                    return results
        return results

    async def retrieve_statutes(self, query: str, jurisdiction: str = "India", top_k: int = 8) -> List[Dict[str, Any]]:
        _ = jurisdiction
        await self._ensure_ingested()

        results = self.db.search(query=query, limit=top_k)
        if results:
            return results

        cleaned = re.sub(r"[^\w\s]", " ", query)
        for q in {cleaned, query.lower(), query.title()}:
            if not q:
                continue
            results = self.db.search(query=q, limit=top_k)
            if results:
                return results

        heuristic = self._heuristic_sections(query)
        if heuristic:
            return heuristic[:top_k]

        token_matches = self._token_search(query, top_k)
        if token_matches:
            return token_matches

        return []
