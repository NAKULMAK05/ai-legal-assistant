import Link from 'next/link'

export default function Home() {
  return (
    <div className="space-y-10">
      <section className="rounded-2xl p-10 shadow-soft bg-gradient-to-br from-primary/15 to-success/15">
        <div className="grid md:grid-cols-2 gap-8 items-center">
          <div>
            <h1 className="text-4xl md:text-5xl font-bold mb-4">Agentic AI Legal Assistant</h1>
            <p className="text-lg opacity-90 mb-6">
              Draft professional Indian legal documents with RAG over IPC statutes and precedent search. Multi-agent orchestration with built-in QA.
            </p>
            <div className="flex gap-3">
              <Link href="/dashboard" className="inline-block px-6 py-3 rounded-2xl bg-primary text-white shadow-soft hover:opacity-90">Start Drafting</Link>
              <Link href="/history" className="inline-block px-6 py-3 rounded-2xl border hover:bg-slate-50">View History</Link>
            </div>
          </div>
          <div className="hidden md:block">
            <div className="rounded-2xl border bg-white/60 dark:bg-slate-900/60 p-6 shadow-soft">
              <div className="text-sm opacity-80">Multi-Agent Flow</div>
              <ul className="mt-3 space-y-2 text-sm">
                <li>1. Case Intake</li>
                <li>2. IPC Retrieval (Chroma)</li>
                <li>3. Precedents (Web Search)</li>
                <li>4. Drafting (Groq → Gemini)</li>
                <li>5. QA Checks</li>
              </ul>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}
