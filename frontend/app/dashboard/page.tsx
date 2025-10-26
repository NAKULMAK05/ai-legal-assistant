"use client"
import { useEffect, useRef, useState } from 'react'
import { CaseForm } from '@/components/CaseForm'

export default function DashboardPage() {
  const [pdfText, setPdfText] = useState('')
  const [voiceActive, setVoiceActive] = useState(false)
  const recogRef = useRef<any>(null)

  useEffect(() => {
    if (typeof window === 'undefined') return
    const w: any = window as any
    const SR = w.SpeechRecognition || w.webkitSpeechRecognition
    if (SR) {
      const r = new SR()
      r.continuous = false
      r.interimResults = true
      r.lang = 'en-IN'
      r.onresult = (e: any) => {
        let transcript = ''
        for (let i = e.resultIndex; i < e.results.length; i++) transcript += e.results[i][0].transcript
        setPdfText(prev => (prev ? prev + ' ' : '') + transcript)
      }
      r.onend = () => setVoiceActive(false)
      recogRef.current = r
    }
  }, [])

  async function onUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0]
    if (!f) return
    const form = new FormData()
    form.append('file', f)
    const res = await fetch('http://localhost:8000/extract-pdf', { method: 'POST', body: form })
    const data = await res.json()
    setPdfText((data?.text || '').slice(0, 10000))
  }

  function toggleVoice() {
    if (!recogRef.current) return
    if (voiceActive) {
      recogRef.current.stop()
      setVoiceActive(false)
    } else {
      setVoiceActive(true)
      recogRef.current.start()
    }
  }

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border p-5 bg-white dark:bg-slate-900">
        <h2 className="text-2xl font-semibold mb-2">Case Intake</h2>
        <p className="text-sm opacity-80 mb-4">Provide parties, jurisdiction, and facts. You can also upload a PDF or dictate facts, then refine before generating.</p>
        <div className="grid md:grid-cols-3 gap-4 mb-4">
          <div className="md:col-span-2">
            <label className="block text-sm mb-2">Upload Case PDF</label>
            <input type="file" accept="application/pdf" onChange={onUpload} className="w-full rounded-2xl border px-3 py-2" />
            {pdfText && <p className="text-xs opacity-70 mt-1">Extracted {pdfText.length} chars</p>}
          </div>
          <div className="flex items-end">
            <button onClick={toggleVoice} className={`px-4 py-2 rounded-2xl border ${voiceActive ? 'bg-success text-white' : ''}`}>{voiceActive ? 'Stop Dictation' : 'Start Dictation'}</button>
          </div>
        </div>
        <CaseForm />
        {pdfText && (
          <div className="mt-4 rounded-2xl border p-3 text-sm">
            <div className="font-medium mb-1">Extracted/Dictated Facts</div>
            <pre className="whitespace-pre-wrap max-h-48 overflow-auto">{pdfText}</pre>
          </div>
        )}
      </div>
    </div>
  )
}
