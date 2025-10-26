"use client"
import { useEffect, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'

export function ChatWidget() {
  const [open, setOpen] = useState(false)
  const [full, setFull] = useState(false)
  const [messages, setMessages] = useState<{ role: 'user'|'assistant', content: string }[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [summarizing, setSummarizing] = useState(false)
  const [provider, setProvider] = useState<'auto'|'gemini'|'groq'>('auto')
  const [copied, setCopied] = useState(false)
  const panelRef = useRef<HTMLDivElement>(null)
  const listRef = useRef<HTMLDivElement>(null)

  const context = (() => {
    if (typeof window === 'undefined') return {}
    const raw = sessionStorage.getItem('ai-legal-results')
    let results: any = null
    try { results = raw ? JSON.parse(raw) : null } catch {}

    const intakeRaw = sessionStorage.getItem('ai-legal-intake')
    let intake: any = null
    try { intake = intakeRaw ? JSON.parse(intakeRaw) : null } catch {}

    return {
      facts: intake?.facts || '',
      parties: intake?.parties || '',
      jurisdiction: intake?.jurisdiction || 'India',
      doc_type: intake?.doc_type || 'document',
      draft: results?.draft || '',
      statutes: results?.statutes || [],
      precedents: results?.precedents || [],
      provider: provider === 'auto' ? '' : provider
    }
  })()

  function normalizeAssistantText(text: string): string {
    if (!text) return ''
    let t = text.replaceAll('**', '**').replaceAll('`', '')
    const hasMdList = /\n-\s|\n\*\s|^\s*-\s|^\s*\*\s/m.test(t)
    if (!hasMdList) {
      const lines = t.split(/\r?\n/)
      const out: string[] = []
      let numbered = false
      let n = 0
      for (let i = 0; i < lines.length; i++) {
        const s = lines[i].trim()
        if (!numbered && (s.startsWith('-') || s.startsWith('*'))) numbered = true
        if (numbered && (s.startsWith('-') || s.startsWith('*'))) {
          const content = s.replace(/^[-*]\s*/, '')
          n += 1
          out.push(`${n}. ${content}`)
        } else {
          out.push(lines[i])
        }
        if (s === '') { numbered = false; n = 0 }
      }
      t = out.join('\n')
    }
    return t.trim()
  }

  useEffect(() => {
    function onKey(e: KeyboardEvent) { if (e.key === 'Escape') setOpen(false) }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  useEffect(() => {
    if (!listRef.current) return
    listRef.current.scrollTop = listRef.current.scrollHeight
  }, [messages, open, full])

  async function sendMessage() {
    if (!input.trim() || loading) return
    const msg = input.trim()
    setMessages(prev => [...prev, { role: 'user', content: msg }])
    setInput('')
    setLoading(true)
    try {
      const res = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: msg, context })
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data?.detail || 'Chat failed')
      const content = normalizeAssistantText(data?.answer || '')
      setMessages(prev => [...prev, { role: 'assistant', content }])
    } catch (e: any) {
      setMessages(prev => [...prev, { role: 'assistant', content: e?.message || 'Something went wrong.' }])
    } finally {
      setLoading(false)
    }
  }

  async function summarize() {
    if (summarizing) return
    setSummarizing(true)
    try {
      const res = await fetch('http://localhost:8000/summarize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ draft: context.draft || '', statutes: context.statutes || [], precedents: context.precedents || [] })
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data?.detail || 'Summarize failed')
      const content = normalizeAssistantText(data?.summary || '')
      setMessages(prev => [...prev, { role: 'assistant', content }])
    } catch (e: any) {
      setMessages(prev => [...prev, { role: 'assistant', content: e?.message || 'Summary unavailable.' }])
    } finally {
      setSummarizing(false)
    }
  }

  function downloadText(text: string, filename: string) {
    const blob = new Blob([text], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    document.body.appendChild(a)
    a.click()
    a.remove()
    URL.revokeObjectURL(url)
  }

  async function copyLastAssistant() {
    const last = [...messages].reverse().find(m => m.role === 'assistant')
    try {
      await navigator.clipboard.writeText(last?.content || '')
      setCopied(true)
      setTimeout(() => setCopied(false), 1200)
    } catch {}
  }

  const lastAssistant = [...messages].reverse().find(m => m.role === 'assistant')?.content || ''

  return (
    <>
      <button aria-label="Open chat" onClick={() => { setOpen(true); setFull(false) }} className="fixed bottom-6 right-6 z-50 px-4 py-3 rounded-full bg-gradient-to-r from-primary to-success text-white shadow-soft hover:opacity-90 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary">
        Ask AI
      </button>

      {open && (<div className="fixed inset-0 z-40 bg-black/20" onClick={() => setOpen(false)} aria-hidden="true"></div>)}

      {open && (
        <div
          ref={panelRef}
          role="dialog"
          aria-modal="true"
          className={
            full
              ? "fixed inset-0 z-50 flex items-center justify-center"
              : "fixed bottom-20 right-6 z-50"
          }
        >
          <div className={full ? "w-full max-w-3xl h-[80vh] rounded-2xl border bg-white dark:bg-slate-900 shadow-soft flex flex-col overflow-hidden" : "w-full max-w-md h-[70vh] rounded-2xl border bg-white dark:bg-slate-900 shadow-soft flex flex-col overflow-hidden"}>
            <div className="px-4 py-3 bg-gradient-to-r from-primary/10 to-success/10 border-b flex items-center justify-between">
              <div>
                <div className="font-semibold">Case Assistant</div>
                <div className="text-xs opacity-70">Context-aware chat for your draft</div>
              </div>
              <div className="flex items-center gap-2">
                <select aria-label="LLM provider" value={provider} onChange={e => setProvider(e.target.value as any)} className="px-2 py-1 rounded-xl border text-sm bg-white dark:bg-slate-900">
                  <option value="auto">Auto</option>
                  <option value="gemini">Gemini</option>
                  <option value="groq">Groq</option>
                </select>
                <button onClick={() => setFull(f => !f)} aria-label="Toggle fullscreen" className="px-2 py-1 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800">{full ? '⤡' : '⤢'}</button>
                <button onClick={() => setOpen(false)} aria-label="Close" className="px-2 py-1 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800">×</button>
              </div>
            </div>

            <div ref={listRef} className="p-4 space-y-3 flex-1 overflow-auto bg-slate-50/50 dark:bg-slate-900">
              {messages.length === 0 && (
                <div className="text-sm opacity-70">Ask about applicable IPC sections, next steps, or clarifications. Use Summarize to get a quick brief.</div>
              )}
              {messages.map((m, i) => (
                <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[80%] break-words rounded-2xl px-4 py-2 shadow ${m.role === 'user' ? 'bg-primary text-white rounded-br-sm' : 'bg-white dark:bg-slate-800 rounded-bl-sm border'}`}>
                    <div className="text-xs opacity-70 mb-1">{m.role === 'user' ? 'You' : 'Assistant'}</div>
                    <div className="prose dark:prose-invert max-w-none">
                      {m.role === 'assistant' ? <ReactMarkdown>{m.content}</ReactMarkdown> : <div className="whitespace-pre-wrap leading-relaxed">{m.content}</div>}
                    </div>
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex justify-start">
                  <div className="max-w-[80%] rounded-2xl px-4 py-2 bg-white dark:bg-slate-800 border shadow">
                    <div className="text-xs opacity-70 mb-1">Assistant</div>
                    <div className="flex items-center gap-1">
                      <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></span>
                      <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '120ms' }}></span>
                      <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '240ms' }}></span>
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="px-4 py-2 border-t bg-white dark:bg-slate-900 flex items-center gap-2">
              <button onClick={summarize} disabled={summarizing} className="px-3 py-2 rounded-xl border hover:bg-slate-50 dark:hover:bg-slate-800 text-sm" aria-label="Summarize draft">
                {summarizing ? 'Summarizing…' : 'Summarize'}
              </button>
              <button onClick={() => downloadText(lastAssistant, 'summary.txt')} className="px-3 py-2 rounded-xl border hover:bg-slate-50 dark:hover:bg-slate-800 text-sm" aria-label="Download last response">
                Download
              </button>
              <button onClick={async () => { await copyLastAssistant() }} className="px-3 py-2 rounded-xl border hover:bg-slate-50 dark:hover:bg-slate-800 text-sm" aria-label="Copy last response">
                {copied ? 'Copied' : 'Copy'}
              </button>
            </div>

            <div className="p-3 border-t bg-white dark:bg-slate-900 flex items-center gap-2">
              <input
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={e => { if (e.key === 'Enter') sendMessage() }}
                placeholder="Ask about IPC sections, procedure, next steps…"
                className="flex-1 rounded-xl border px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary"
                aria-label="Chat input"
              />
              <button onClick={sendMessage} disabled={loading || !input.trim()} className="px-4 py-2 rounded-xl bg-success text-white hover:opacity-90 disabled:opacity-50" aria-label="Send message">
                Send
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
