export function Footer() {
  return (
    <footer className="border-t mt-12 bg-white/50 dark:bg-slate-900/50">
      <div className="container mx-auto px-4 py-8 grid md:grid-cols-3 gap-6 text-sm">
        <div>
          <div className="font-semibold mb-2">AI Legal Assistant</div>
          <p className="text-slate-600 dark:text-slate-300">Agentic drafting, RAG over IPC, and QA checks in a modern interface.</p>
        </div>
        <div>
          <div className="font-semibold mb-2">Product</div>
          <ul className="space-y-1 text-slate-600 dark:text-slate-300">
            <li>Dashboard</li>
            <li>History</li>
            <li>Case Chat</li>
          </ul>
        </div>
        <div>
          <div className="font-semibold mb-2">Support</div>
          <ul className="space-y-1 text-slate-600 dark:text-slate-300">
            <li>Docs</li>
            <li>Diagnostics</li>
            <li>Contact</li>
          </ul>
        </div>
      </div>
      <div className="border-t text-xs text-slate-500 dark:text-slate-400 py-4">
        <div className="container mx-auto px-4">© {new Date().getFullYear()} AI Legal Assistant. Demo only.</div>
      </div>
    </footer>
  )
}
