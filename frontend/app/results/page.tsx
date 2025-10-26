"use client"
import { useSearchParams } from 'next/navigation'
import { useEffect, useMemo, useState } from 'react'
import { DraftViewer } from '@/components/DraftViewer'
import { QAResult } from '@/components/QAResult'

export default function ResultsPage() {
  const params = useSearchParams()
  const [data, setData] = useState<any>(null)
  const [qa, setQa] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)
  const [tab, setTab] = useState<'draft' | 'sources' | 'qa'>('draft')
  const [copied, setCopied] = useState(false)
  const [mode, setMode] = useState<'lawyer'|'client'>('lawyer')
  const [clientSummary, setClientSummary] = useState<string>('')

  const statutes = useMemo(() => data?.statutes || [], [data])
  const precedents = useMemo(() => data?.precedents || [], [data])
  const provider = data?.meta?.provider
  const fallback = data?.meta?.fallback_reason

  useEffect(() => {
    const draftParam = params.get('draft')
    if (draftParam) {
      try {
        const parsed = JSON.parse(decodeURIComponent(draftParam))
        setData(parsed)
        fetch('http://localhost:8000/qa', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ draft_text: parsed?.draft || '' })
        })
          .then(async r => ({ ok: r.ok, json: await r.json() }))
          .then(({ ok, json }) => setQa(ok ? json : null))
          .catch(() => setQa(null))
      } catch (e: any) {
        setError('Failed to parse results payload')
      }
      return
    }
    try {
      const raw = typeof window !== 'undefined' ? sessionStorage.getItem('ai-legal-results') : null
      if (raw) {
        const parsed = JSON.parse(raw)
        setData(parsed)
        fetch('http://localhost:8000/qa', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ draft_text: parsed?.draft || '' })
        })
          .then(async r => ({ ok: r.ok, json: await r.json() }))
          .then(({ ok, json }) => setQa(ok ? json : null))
          .catch(() => setQa(null))
      } else {
        setError('No results found. Please generate a draft again.')
      }
    } catch {
      setError('Failed to load results.')
    }
  }, [params])

  useEffect(() => {
    if (mode === 'client' && data?.draft) {
      fetch('http://localhost:8000/summarize-client', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ draft: data.draft, statutes, precedents })
      }).then(async r => ({ ok: r.ok, json: await r.json() }))
        .then(({ ok, json }) => {
          if (ok) setClientSummary(json?.summary || '')
        }).catch(() => {})
    }
  }, [mode, data, statutes, precedents])

  if (!data) return <div>Loading results...</div>

  async function onCopy() {
    try {
      const text = mode === 'client' ? clientSummary : (data?.draft || '')
      await navigator.clipboard.writeText(text)
      setCopied(true)
      setTimeout(() => setCopied(false), 1200)
    } catch {}
  }

  function onDownload() {
    const text = mode === 'client' ? clientSummary : (data?.draft || '')
    const blob = new Blob([text], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = mode === 'client' ? 'client-summary.txt' : 'legal-draft.txt'
    document.body.appendChild(a)
    a.click()
    a.remove()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="rounded-2xl border p-5 bg-white dark:bg-slate-900 shadow-soft">
        <div className="flex items-center justify-between gap-4 flex-wrap">
          <div className="min-w-[240px]">
            <div className="text-xs opacity-70">Results</div>
            <h1 className="text-2xl font-semibold">{mode === 'client' ? 'Client View' : 'Lawyer View'}</h1>
          </div>
          <div className="flex items-center gap-2">
            {/* Segmented control for tabs */}
            <div className="inline-flex rounded-xl border bg-slate-50 dark:bg-slate-800 p-1">
              <button onClick={() => setTab('draft')} className={`px-3 py-1.5 rounded-lg text-sm ${tab==='draft' ? 'bg-white dark:bg-slate-900 shadow' : ''}`}>Draft</button>
              <button onClick={() => setTab('sources')} className={`px-3 py-1.5 rounded-lg text-sm ${tab==='sources' ? 'bg-white dark:bg-slate-900 shadow' : ''}`}>Sources</button>
              <button onClick={() => setTab('qa')} className={`px-3 py-1.5 rounded-lg text-sm ${tab==='qa' ? 'bg-white dark:bg-slate-900 shadow' : ''}`}>QA</button>
            </div>
            <div className="inline-flex rounded-xl border bg-slate-50 dark:bg-slate-800 p-1">
              <button onClick={() => setMode('lawyer')} className={`px-3 py-1.5 rounded-lg text-sm ${mode==='lawyer' ? 'bg-white dark:bg-slate-900 shadow' : ''}`}>Lawyer</button>
              <button onClick={() => setMode('client')} className={`px-3 py-1.5 rounded-lg text-sm ${mode==='client' ? 'bg-white dark:bg-slate-900 shadow' : ''}`}>Client</button>
            </div>
            <button aria-label="Copy" onClick={onCopy} className="px-3 py-2 rounded-xl border hover:bg-slate-50 dark:hover:bg-slate-800">
              {copied ? 'Copied' : 'Copy'}
            </button>
            <button aria-label="Download" onClick={onDownload} className="px-3 py-2 rounded-xl border hover:bg-slate-50 dark:hover:bg-slate-800">
              Download
            </button>
          </div>
        </div>
        {error && <div className="mt-3 text-sm text-red-600">{error}</div>}
        {(fallback || !provider) && (
          <div className="mt-3 rounded-xl border p-3 text-sm bg-yellow-50">
            Draft used a fallback path. Provider: {provider || 'none'}. {fallback ? `Reason: ${fallback}` : ''}
          </div>
        )}
      </div>

      {/* Content */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-8 space-y-4">
          <div className="rounded-2xl border p-5 bg-white dark:bg-slate-900 shadow-soft">
            {mode === 'client' ? (
              <article className="prose dark:prose-invert max-w-none">
                <h2>Client Summary</h2>
                <pre className="whitespace-pre-wrap text-sm">{clientSummary || 'Generating client summary...'}</pre>
              </article>
            ) : (
              tab === 'draft' ? (
                <DraftViewer draft={data.draft || ''} statutes={statutes} precedents={precedents} />
              ) : tab === 'sources' ? (
                <div className="space-y-6">
                  <div>
                    <h4 className="font-semibold mb-2">Statutes</h4>
                    <ul className="space-y-2 text-sm">
                      {(statutes||[]).map((s: any, i: number) => (
                        <li key={i} className="p-2 rounded-xl bg-slate-50 dark:bg-slate-800">
                          <div className="font-medium">Section {s.section || '—'}</div>
                          <div className="opacity-80">{s.description || s.text || 'No description'}</div>
                          <div className="opacity-70">Offense: {s.offense || '—'} · Punishment: {s.punishment || '—'}</div>
                        </li>
                      ))}
                      {!(statutes||[]).length && <li className="opacity-70">No statutes available</li>}
                    </ul>
                  </div>
                  <div>
                    <h4 className="font-semibold mb-2">Precedents</h4>
                    <ul className="space-y-2 text-sm">
                      {(precedents||[]).map((p: any, i: number) => (
                        <li key={i} className="p-2 rounded-xl bg-slate-50 dark:bg-slate-800">
                          <a className="text-primary font-medium" href={p.url} target="_blank" rel="noreferrer">{p.title || p.url}</a>
                          <div className="opacity-80">{p.summary || 'No summary available'}</div>
                        </li>
                      ))}
                      {!(precedents||[]).length && <li className="opacity-70">No precedents available</li>}
                    </ul>
                  </div>
                </div>
              ) : (
                <QAResult result={qa} />
              )
            )}
          </div>
        </div>

        {/* Insights Sidebar */}
        <aside className="lg:col-span-4 space-y-4 lg:sticky lg:top-20 self-start">
          <div className="rounded-2xl border p-4 bg-white dark:bg-slate-900">
            <h4 className="font-semibold">Insights</h4>
            <div className="mt-2 grid grid-cols-3 gap-2 text-center">
              <div className="rounded-xl bg-slate-50 dark:bg-slate-800 p-3">
                <div className="text-xs opacity-70">Statutes</div>
                <div className="text-lg font-semibold">{Array.isArray(statutes) ? statutes.length : 0}</div>
              </div>
              <div className="rounded-xl bg-slate-50 dark:bg-slate-800 p-3">
                <div className="text-xs opacity-70">Precedents</div>
                <div className="text-lg font-semibold">{Array.isArray(precedents) ? precedents.length : 0}</div>
              </div>
              <div className="rounded-xl bg-slate-50 dark:bg-slate-800 p-3">
                <div className="text-xs opacity-70">Confidence</div>
                <div className="text-lg font-semibold">{qa?.confidence ? Math.round(qa.confidence * 100) : 0}%</div>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border p-4 bg-white dark:bg-slate-900">
            <h4 className="font-semibold mb-2">Key Statutes</h4>
            <div className="flex flex-wrap gap-2">
              {(statutes || []).slice(0, 10).map((s: any, i: number) => (
                <span key={i} className="px-3 py-1 rounded-full text-sm bg-primary/10 text-primary">
                  Sec {s.section}
                </span>
              ))}
              {!(statutes || []).length && <span className="text-sm opacity-70">No statutes available</span>}
            </div>
          </div>

          <div className="rounded-2xl border p-4 bg-white dark:bg-slate-900">
            <h4 className="font-semibold mb-2">Precedents</h4>
            <ul className="space-y-2 text-sm">
              {(precedents || []).slice(0, 6).map((p: any, i: number) => (
                <li key={i} className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800">
                  <a className="text-primary font-medium" href={p.url} target="_blank" rel="noreferrer">{p.title || p.url}</a>
                  <div className="opacity-80 mt-1 line-clamp-3">{p.summary || 'No summary available'}</div>
                </li>
              ))}
              {!(precedents || []).length && <li className="opacity-70">No precedents available</li>}
            </ul>
          </div>
        </aside>
      </div>
    </div>
  )
}
