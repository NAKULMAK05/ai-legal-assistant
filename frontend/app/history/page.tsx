"use client"
import { useEffect, useState } from 'react'

export default function HistoryPage() {
  const [items, setItems] = useState<any[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetch('http://localhost:8000/history')
      .then(async r => ({ ok: r.ok, json: await r.json() }))
      .then(({ ok, json }) => {
        if (!ok) throw new Error('Failed to load history')
        setItems(json?.items || [])
      })
      .catch(e => setError(e?.message || 'Failed to load history'))
  }, [])

  return (
    <div className="space-y-4">
      <h2 className="text-3xl font-semibold">Saved Drafts</h2>
      {error && <div className="text-sm text-red-600">{error}</div>}
      <div className="rounded-2xl border overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50">
            <tr>
              <th className="text-left p-3">When</th>
              <th className="text-left p-3">Parties</th>
              <th className="text-left p-3">Jurisdiction</th>
              <th className="text-left p-3">Doc Type</th>
              <th className="text-left p-3">IPC Sections</th>
            </tr>
          </thead>
          <tbody>
            {items.map((it) => (
              <tr key={it.id} className="border-t">
                <td className="p-3">{new Date(it.created_at).toLocaleString()}</td>
                <td className="p-3">{it.parties}</td>
                <td className="p-3">{it.jurisdiction}</td>
                <td className="p-3">{it.doc_type}</td>
                <td className="p-3">{it.statutes || '—'}</td>
              </tr>
            ))}
            {!items.length && (
              <tr>
                <td colSpan={5} className="p-6 text-center opacity-70">No history yet.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
