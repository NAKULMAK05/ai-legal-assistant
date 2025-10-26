import re
from typing import Dict, Any, List
from tools.sqlite_tool import IPCSqliteClient


class QAAgent:
    def __init__(self) -> None:
        self.db = IPCSqliteClient()

    async def evaluate(self, draft_text: str) -> Dict[str, Any]:
        warnings: List[str] = []
        notes: List[str] = []
        score = 1.0

        cited_sections = set(re.findall(r"Section\s+(\d+[A-Z]?)", draft_text, flags=re.IGNORECASE))
        missing = []
        for sec in cited_sections:
            res = self.db.get_section(sec)
            if not res:
                missing.append(sec)
        if missing:
            warnings.append(f"Cited sections not found in IPC database: {', '.join(sorted(missing))}")
            score -= min(0.3, 0.05 * len(missing))

        if not cited_sections:
            warnings.append("No IPC sections cited in the draft. Consider adding relevant statutes.")
            score -= 0.2

        required_headings = ["Introduction", "Jurisdiction", "Facts", "Applicable Law", "Analysis", "Prayer", "Relief"]
        missing_heads = [h for h in required_headings if re.search(rf"^\s*{h}\b", draft_text, flags=re.IGNORECASE | re.MULTILINE) is None]
        if missing_heads:
            notes.append(f"Missing headings: {', '.join(missing_heads)}")
            score -= min(0.2, 0.03 * len(missing_heads))

        score = max(0.0, min(1.0, round(score, 2)))
        return {"warnings": warnings, "notes": notes, "confidence": score}
