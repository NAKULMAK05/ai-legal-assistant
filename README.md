# AI Legal Assistant (Agentic, RAG + QA)

End-to-end multi-agent AI legal drafting assistant for Indian Penal Code workflows. Backend: FastAPI + ChromaDB + Groq/OpenAI. Frontend: Next.js 14 + Tailwind.

## Features
- Multi-agent orchestration: intake, IPC statute retrieval (Chroma), precedent retrieval (Tavily/Bing), drafting (LLM), QA checks
- RAG using ChromaDB populated with Indian Penal Code dataset (Section, Description, Offense, Punishment)
- Strict JSON API responses
- Modern UI with dark/light mode and gradients

## Prerequisites
- Python 3.10+
- Node.js 18+
- Kaggle IPC dataset CSV (columns: Section, Description, Offense, Punishment)

## Backend Setup
```bash
cd backend
python -m venv venv
# Windows (PowerShell)
./venv/Scripts/Activate.ps1
# macOS/Linux
# source venv/bin/activate

pip install -r requirements.txt
copy .env.example .env  # or manually create
```

Set environment variables in `backend/.env`:
- `GROQ_API_KEY` (primary) and/or `OPENAI_API_KEY` (fallback)
- `TAVILY_API_KEY` or `BING_SEARCH_API_KEY`
- `CHROMA_DIR=./chroma`

### Ingest IPC dataset
```bash
python scripts/ingest_ipc.py --file ../data/ipc_sections.csv
```

### Run API
```bash
uvicorn main:app --reload
```

## Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000`.

## API Endpoints
- POST `/ingest` { file: string }
- POST `/generate-draft` { facts, parties, jurisdiction, doc_type }
- POST `/qa` { draft_text }

## Notes
- Drafting uses Groq (preferred) with OpenAI fallback
- QA flags: hallucinated statutes (not found in Chroma), missing headings, missing citations
- For production, restrict CORS and secure keys
