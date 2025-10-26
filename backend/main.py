from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime
import pdfplumber

from orchestrator import generate_draft_flow, qa_flow
from utils.llm import complete_text_with_meta, complete_text_with_provider, llm_keys_present
from diagnostics import run_diagnostics
from tools.sqlite_tool import IPCSqliteClient
from agents.chat_agent import ChatAgent

# Ensure we load env from backend/.env regardless of cwd
load_dotenv(dotenv_path=Path(__file__).resolve().parent / '.env', override=False)

app = FastAPI(title="AI Legal Assistant", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Ensure IPC table exists on startup
@app.on_event("startup")
def ensure_ipc_schema():
    IPCSqliteClient().init_schema()


# 📦 Request Models
class IngestRequest(BaseModel):
    file: str

class GenerateDraftRequest(BaseModel):
    facts: str
    parties: str
    jurisdiction: str
    doc_type: str

class QARequest(BaseModel):
    draft_text: str


class ChatRequest(BaseModel):
    message: str
    context: dict


class SummarizeRequest(BaseModel):
    draft: str
    statutes: list
    precedents: list


# 🚀 Routes

@app.post("/ingest")
async def ingest(req: IngestRequest):
    try:
        from scripts.ingest_ipc import ingest_csv
        count = await ingest_csv(req.file)  # ✅ sync call
        return {"status": "ok", "records": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/kb/health")
async def kb_health():
    db = IPCSqliteClient()
    return {"status": "ok", "count": db.count()}


@app.get("/kb/section/{section}")
async def kb_section(section: str):
    db = IPCSqliteClient()
    data = db.get_section(section) or db.get_section_loose(section)
    if not data:
        raise HTTPException(status_code=404, detail="Section not found")
    return data


@app.get("/llm/test")
async def llm_test():
    keys = llm_keys_present()
    # Prefer Gemini for the test if available
    text, provider = await complete_text_with_provider("Reply with the single word: READY", 'gemini' if keys.get('gemini') else 'groq')
    return {"text": text, "provider": provider, "keys": keys}


@app.get("/diagnostics")
async def diagnostics():
    return await run_diagnostics()


@app.post("/generate-draft")
async def generate_draft(req: GenerateDraftRequest):
    try:
        result = await generate_draft_flow(req.model_dump())
        if not result.get("draft"):
            result["draft"] = "Unable to generate a draft at this time. Please verify API keys and try again."
        # Auto-save to history
        db = IPCSqliteClient()
        history_id = db.add_history(
            parties=req.parties,
            jurisdiction=req.jurisdiction,
            doc_type=req.doc_type,
            statutes=result.get("statutes") or [],
            created_at=datetime.utcnow().isoformat()
        )
        result["history_id"] = history_id
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/qa")
async def qa(req: QARequest):
    try:
        result = await qa_flow(req.draft_text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat")
async def chat(req: ChatRequest):
    try:
        agent = ChatAgent()
        # pass along draft text if provided in context
        answer = await agent.answer(req.message, req.context)
        return answer
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/summarize")
async def summarize(req: SummarizeRequest):
    statutes_text = "\n".join([
        f"Section {s.get('section')}: {s.get('description')} (Offense: {s.get('offense')}; Punishment: {s.get('punishment')})"
        for s in (req.statutes or []) if isinstance(s, dict)
    ])
    precedents_text = "\n".join([
        f"- {p.get('title')} — {p.get('summary')} ({p.get('url')})"
        for p in (req.precedents or []) if isinstance(p, dict)
    ])
    prompt = f"""
You are creating a professional case summary. Output PLAIN TEXT only (no markdown). Use EXACT format below:

Summary
1. <concise key takeaway>
2. <concise key takeaway>
3. <concise key takeaway>

Short Paragraph
<3-5 sentences executive summary>

Draft:
{req.draft[:4000]}

Statutes:
{statutes_text}

Precedents:
{precedents_text}
""".strip()
    text, provider = await complete_text_with_meta(prompt)

    def normalize(txt: str) -> str:
        if not txt:
            return ""
        t = txt.replace("**", "").replace("`", "")
        # Convert leading markdown bullets to numbered list for the first block
        lines = [l.rstrip() for l in t.splitlines()]
        out = []
        numbered = False
        n = 0
        for i, l in enumerate(lines):
            s = l.strip()
            if s.startswith(('-', '*')) and not numbered:
                numbered = True
            if numbered and (s.startswith('-') or s.startswith('*')):
                content = s.lstrip('-* ').strip()
                n += 1
                out.append(f"{n}. {content}")
            else:
                out.append(l)
        # Ensure headings exist
        final = "\n".join(out).strip()
        if not final.lower().startswith("summary"):
            final = "Summary\n" + final
        return final

    if not text:
        text = "Summary\n1. Unable to generate summary at this time.\n\nShort Paragraph\nA summary could not be produced due to upstream issues."
    clean = normalize(text)
    return {"summary": clean, "meta": {"provider": provider}}


@app.post("/summarize-client")
async def summarize_client(req: SummarizeRequest):
    statutes_text = ", ".join([f"Sec {s.get('section')}" for s in (req.statutes or []) if isinstance(s, dict) and s.get('section')])
    prompt = f"""
Explain the draft and legal context in plain English for a layman and in detail. Avoid legal jargon; give actionable guidance.

Output PLAIN TEXT only (no markdown). Use EXACT format below:

What This Means
1. <simple takeaway>
2. <simple takeaway>

Next Steps
1. <action>
2. <action>

Draft (excerpt):
{req.draft[:2000]}

Mentioned statutes: {statutes_text}
""".strip()
    text, provider = await complete_text_with_meta(prompt)
    if not text:
        text = "What This Means\n1. Plain-language explanation unavailable.\n\nNext Steps\n1. Try again later."
    return {"summary": text, "meta": {"provider": provider}}


@app.post("/extract-pdf")
async def extract_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail='Only PDF files are supported.')
    try:
        with pdfplumber.open(file.file) as pdf:
            text = "\n".join(page.extract_text() or '' for page in pdf.pages)
        # Simple truncation and whitespace normalize
        text = (text or '').strip()
        return {"text": text[:20000]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# History endpoints
@app.get("/history")
async def list_history(limit: int = 100):
    db = IPCSqliteClient()
    return {"items": db.list_history(limit)}


@app.get("/")
async def root():
    return {"service": "AI Legal Assistant", "status": "ok"}