import os
from typing import Dict, Any
from utils.llm import complete_text_with_meta
from tools.chroma_tool import ChromaClient
from tools.search_tool import WebSearchClient


async def run_diagnostics() -> Dict[str, Any]:
    status: Dict[str, Any] = {
        "env": {
            "GROQ_API_KEY": bool(os.getenv("GROQ_API_KEY")),
            "GOOGLE_API_KEY": bool(os.getenv("GOOGLE_API_KEY")),
            "TAVILY_API_KEY": bool(os.getenv("TAVILY_API_KEY")),
            "BING_SEARCH_API_KEY": bool(os.getenv("BING_SEARCH_API_KEY")),
        }
    }

    # LLM test
    try:
        text, provider = await complete_text_with_meta("Reply with the single word: READY")
        status["llm"] = {"provider": provider, "ok": (text.strip().upper() == "READY")}
    except Exception as e:
        status["llm"] = {"provider": None, "ok": False, "error": str(e)}

    # Chroma
    try:
        chroma = ChromaClient()
        count = await chroma.count()
        status["chroma"] = {"count": count, "ok": count > 0}
    except Exception as e:
        status["chroma"] = {"count": 0, "ok": False, "error": str(e)}

    # Search
    search = WebSearchClient()
    try:
        res = await search.search("test query site:example.com", top_k=1)
        status["search"] = {"ok": True, "results": len(res)}
    except Exception as e:
        status["search"] = {"ok": False, "error": str(e)}

    return status
