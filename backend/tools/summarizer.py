from typing import Optional
import httpx
from utils.llm import complete_text


class Summarizer:
    async def summarize(self, url: Optional[str] = None, title: str = "", snippet: str = "") -> str:
        base = snippet
        if url:
            try:
                async with httpx.AsyncClient(timeout=20) as client:
                    resp = await client.get(url)
                    if resp.status_code == 200:
                        # crude content sample, avoid huge payloads
                        text = resp.text[:8000]
                        base = text or snippet
            except Exception:
                pass
        prompt = f"Summarize the following legal case page briefly (3-5 sentences) focusing on holding and relevance to facts). Title: {title}\n\nContent:\n{base}"
        return await complete_text(prompt)
