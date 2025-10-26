from typing import List, Dict, Any
from utils.llm import complete_text_with_meta


def _template_draft(
    facts: str,
    statutes: List[Dict[str, Any]],
    jurisdiction: str,
    doc_type: str,
    parties: str
) -> str:
    """
    Generates a fallback professional legal draft when LLM fails.

    Args:
        facts (str): Case facts.
        statutes (List[Dict[str, Any]]): List of statutes with keys 'section', 'description', 'offense', 'punishment'.
        jurisdiction (str): Jurisdiction for the case.
        doc_type (str): Type of legal document being drafted.
        parties (str): Parties involved in the case.

    Returns:
        str: Structured legal draft text.
    """
    statutes_text = "\n".join(
        f"{idx+1}. Section {s.get('section')}: {s.get('description')} "
        f"(Offense: {s.get('offense')}; Punishment: {s.get('punishment')})"
        for idx, s in enumerate(statutes) if s
    ) or "No statutes retrieved."

    draft_sections = [
        f"IN THE COURT OF THE HON’BLE {doc_type.upper()} (____)",
        "AT __________ (District), STATE OF __________",
        "",
        "--------------------------------------------------------------",
        "                         PLAINT / DRAFT",
        "--------------------------------------------------------------",
        "",
        "1. INTRODUCTION",
        "This draft is automatically generated as a structured preliminary document. "
        "It should be reviewed by a qualified legal professional before filing.",
        "",
        "2. JURISDICTION",
        jurisdiction or "India",
        "",
        "3. PARTIES",
        parties or "N/A",
        "",
        "4. FACTS",
        facts or "N/A",
        "",
        "5. APPLICABLE LAW",
        statutes_text,
        "",
        "6. ANALYSIS",
        "Further legal analysis should be conducted to determine the applicability of the listed statutes, "
        "evidentiary support, and remedies available under law.",
        "",
        "7. PRAYER / RELIEF",
        f"This {doc_type or 'document'} seeks appropriate legal reliefs under applicable law, "
        "including compensation, injunctions, or other remedies as relevant.",
        "",
        "8. LIMITATIONS",
        "This draft is a fallback due to upstream LLM unavailability or empty response. "
        "Human verification is strongly recommended."
    ]

    return "\n".join(draft_sections)


class DraftingAgent:
    """
    AI-assisted drafting agent for professional Indian legal documents.
    Generates detailed court-ready drafts with proper headings, numbering, and formatting.
    """

    async def draft(
        self,
        facts: str,
        parties: str,
        jurisdiction: str,
        doc_type: str,
        statutes: List[Dict[str, Any]],
        precedents: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Drafts a legal document using LLM and falls back to a deterministic template if needed.

        Args:
            facts (str): Case facts.
            parties (str): Parties involved in the case.
            jurisdiction (str): Legal jurisdiction.
            doc_type (str): Type of legal document (e.g., plaint, notice).
            statutes (List[Dict[str, Any]]): List of relevant statutes.
            precedents (List[Dict[str, Any]]): List of relevant case precedents.

        Returns:
            Dict[str, Any]: Drafted text and metadata.
        """
        # Prepare statutes and precedents
        statutes_text = "\n".join(
            f"{idx+1}. Section {s.get('section')}: {s.get('description')} "
            f"(Offense: {s.get('offense')}; Punishment: {s.get('punishment')})"
            for idx, s in enumerate(statutes) if s
        ) or "No statutes retrieved."

        precedents_text = "\n".join(
            f"{idx+1}. {p.get('title')} — {p.get('summary')} ({p.get('url')})"
            for idx, p in enumerate(precedents) if p
        ) or "No precedents retrieved."

        # Create LLM prompt for professional, detailed draft
        prompt = f"""
You are a senior Indian legal associate. Draft a professional {doc_type} in formal Indian court style, suitable for filing.
Include proper court headings, numbered sections, bullet points or tables for facts, and clearly formatted statutes and precedents.
Cite only statutes you are confident about; avoid speculation.

Facts:
{facts}

Parties:
{parties}

Jurisdiction:
{jurisdiction}

Relevant IPC Statutes:
{statutes_text}

Key Precedents:
{precedents_text}

Draft Requirements:
- Headings: Introduction; Jurisdiction; Parties; Facts; Applicable Law; Analysis; Prayer/Relief; Limitations.
- Concise paragraphs, Indian legal tone, professional formatting.
- Include placeholders for court details, evidence, notices, and attachments.
- Output only the draft body text.
""".strip()

        text, provider = await complete_text_with_meta(prompt)

        # Fallback if LLM fails
        fallback_reason = None
        if not text:
            text = _template_draft(facts=facts, statutes=statutes, jurisdiction=jurisdiction, doc_type=doc_type, parties=parties)
            provider = provider or "none"
            fallback_reason = "llm_empty_response"

        return {"text": text, "meta": {"provider": provider, "fallback_reason": fallback_reason}}
