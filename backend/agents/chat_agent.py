from typing import Dict, Any, List
from utils.llm import complete_text_with_meta, complete_text_with_provider


class ChatAgent:
    async def answer(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        facts: str = context.get("facts", "")
        parties: str = context.get("parties", "")
        jurisdiction: str = context.get("jurisdiction", "India")
        doc_type: str = context.get("doc_type", "document")
        statutes: List[Dict[str, Any]] = context.get("statutes", []) or []
        precedents: List[Dict[str, Any]] = context.get("precedents", []) or []
        draft: str = context.get("draft", "")
        provider_pref: str = context.get("provider", "")

        statutes_text = "\n".join([
            f"Section {s.get('section')}: {s.get('description')} (Offense: {s.get('offense')}; Punishment: {s.get('punishment')})"
            for s in statutes if s
        ]) or "(no statutes)"
        precedents_text = "\n".join([
            f"- {p.get('title')} — {p.get('summary')} ({p.get('url')})"
            for p in precedents if p
        ]) or "(no precedents)"

        prompt = f"""
You are a helpful Indian legal associate chatbot. Answer the user's question based on the case context below. If unsure, say so and suggest what information is missing. Keep answers concise and practical, using bullet points where helpful.

User question:
{message}

Case context:
- Parties: {parties}
- Jurisdiction: {jurisdiction}
- Document type: {doc_type}
- Facts:\n{facts}

Relevant IPC Statutes:\n{statutes_text}

Relevant Precedents:\n{precedents_text}

Current Draft (if any):\n{draft[:2000]}

Guidelines:
- Reference IPC sections by number where appropriate.
- Avoid hallucinations; only cite what is provided or clearly applicable.
- Suggest next steps (e.g., evidence, filings) when useful.
""".strip()
        if provider_pref:
            text, provider = await complete_text_with_provider(prompt, provider_pref)
        else:
            text, provider = await complete_text_with_meta(prompt)
        if not text:
            text = (
                "I couldn’t generate a specific answer right now. Please verify API connectivity.\n\n"
                "Based on your context, consider: \n"
                "- Identify applicable IPC sections from facts (e.g., via keywords: defamation 499/500; trespass 441/447; cheating 415/420).\n"
                "- List key evidence to gather (documents, witnesses, records).\n"
                "- Decide interim reliefs (notice, complaint, injunction)."
            )
        return {"answer": text, "meta": {"provider": provider or provider_pref or None}}
