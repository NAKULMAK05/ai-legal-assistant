import asyncio
from typing import Dict, Any

from agents.case_intake import CaseIntakeAgent
from agents.statute_agent import StatuteRetrievalAgent
from agents.precedent_agent import PrecedentRetrievalAgent
from agents.drafting_agent import DraftingAgent
from agents.qa_agent import QAAgent


async def generate_draft_flow(payload: Dict[str, Any]) -> Dict[str, Any]:
    intake = CaseIntakeAgent()
    statute_agent = StatuteRetrievalAgent()
    precedent_agent = PrecedentRetrievalAgent()
    drafter = DraftingAgent()

    normalized_case = await intake.normalize(payload)

    statutes_task = asyncio.create_task(
        statute_agent.retrieve_statutes(query=normalized_case["facts"], jurisdiction=normalized_case["jurisdiction"])
    )
    precedents_task = asyncio.create_task(
        precedent_agent.search_precedents(query=normalized_case["facts"], jurisdiction=normalized_case["jurisdiction"])
    )

    statutes = []
    precedents = []
    try:
        statutes, precedents = await asyncio.gather(statutes_task, precedents_task)
    except Exception:
        # Try to recover each separately
        try:
            statutes = await statute_agent.retrieve_statutes(
                query=normalized_case["facts"], jurisdiction=normalized_case["jurisdiction"]
            )
        except Exception:
            statutes = []
        try:
            precedents = await precedent_agent.search_precedents(
                query=normalized_case["facts"], jurisdiction=normalized_case["jurisdiction"]
            )
        except Exception:
            precedents = []

    draft = await drafter.draft(
        facts=normalized_case["facts"],
        parties=normalized_case["parties"],
        jurisdiction=normalized_case["jurisdiction"],
        doc_type=normalized_case["doc_type"],
        statutes=statutes,
        precedents=precedents,
    )

    return {
        "draft": draft.get("text", ""),
        "statutes": statutes,
        "precedents": precedents,
        "meta": draft.get("meta", {}),
    }


async def qa_flow(draft_text: str) -> Dict[str, Any]:
    qa_agent = QAAgent()
    result = await qa_agent.evaluate(draft_text)
    return result
