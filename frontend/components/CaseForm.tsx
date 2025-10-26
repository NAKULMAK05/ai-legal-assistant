"use client"
import { useState } from 'react'
import { useRouter } from 'next/navigation'

export function CaseForm() {
  const [facts, setFacts] = useState('')
  const [parties, setParties] = useState('')
  const [jurisdiction, setJurisdiction] = useState('India')
  const [docType, setDocType] = useState('complaint')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const router = useRouter()

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError(null)
    setLoading(true)
    try {
      const intake = { facts, parties, jurisdiction, doc_type: docType }
      sessionStorage.setItem('ai-legal-intake', JSON.stringify(intake))

      const res = await fetch('http://localhost:8000/generate-draft', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(intake)
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data?.detail || 'Failed to generate draft')
      sessionStorage.setItem('ai-legal-results', JSON.stringify(data))
      router.push('/results')
    } catch (e: any) {
      setError(e?.message || 'Unexpected error')
      setLoading(false)
    }
  }

  return (
    <form onSubmit={onSubmit} className="space-y-6">
      <div className="rounded-2xl border p-4">
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm mb-2">Parties</label>
            <input value={parties} onChange={e => setParties(e.target.value)} className="w-full rounded-2xl border px-3 py-2" placeholder="Complainant vs Accused" />
            <p className="text-xs opacity-70 mt-1">E.g., Rajesh Kumar (Complainant) vs Anil Sharma (Accused)</p>
          </div>
          <div>
            <label className="block text-sm mb-2">Jurisdiction</label>
            <input value={jurisdiction} onChange={e => setJurisdiction(e.target.value)} className="w-full rounded-2xl border px-3 py-2" placeholder="India" />
          </div>
        </div>
      </div>
      <div className="rounded-2xl border p-4">
        <div>
          <label className="block text-sm mb-2">Type of Document</label>
          <select value={docType} onChange={e => setDocType(e.target.value)} className="w-full rounded-2xl border px-3 py-2">
            <option value="complaint">Complaint</option>
            <option value="bail application">Bail Application</option>
            <option value="written statement">Written Statement</option>
            <option value="legal notice">Legal Notice</option>
          </select>
        </div>
      </div>
      <div className="rounded-2xl border p-4">
        <label className="block text-sm mb-2">Facts</label>
        <textarea value={facts} onChange={e => setFacts(e.target.value)} className="w-full min-h-[220px] rounded-2xl border px-3 py-2" placeholder="Describe facts, dates, acts alleged..." />
        <p className="text-xs opacity-70 mt-1">Include key dates, amounts, alleged acts, and relevant context.</p>
      </div>
      {error && <div className="text-sm text-red-600">{error}</div>}
      <div className="flex gap-3">
        <button disabled={loading} className="px-6 py-3 rounded-2xl bg-success text-white shadow-soft hover:opacity-90">
          {loading ? 'Generating…' : 'Generate Draft'}
        </button>
        <button type="button" disabled={loading} className="px-4 py-3 rounded-2xl border" onClick={() => { setFacts(''); setParties(''); setJurisdiction('India'); setDocType('complaint'); setError(null); sessionStorage.removeItem('ai-legal-intake'); }}>Reset</button>
      </div>
    </form>
  )
}
