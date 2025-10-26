from typing import Dict, Any


class CaseIntakeAgent:
    async def normalize(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        facts = payload.get("facts", "").strip()
        parties = payload.get("parties", "").strip()
        jurisdiction = payload.get("jurisdiction", "India").strip() or "India"
        doc_type = payload.get("doc_type", "complaint").strip() or "complaint"
        return {
            "facts": facts,
            "parties": parties,
            "jurisdiction": jurisdiction,
            "doc_type": doc_type,
        }
