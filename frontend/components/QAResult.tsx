export function QAResult({ result }: { result: any }) {
  if (!result) return (
    <div className="rounded-2xl border p-4">
      <h4 className="font-semibold mb-2">Quality Checks</h4>
      <div className="text-sm opacity-70">Awaiting analysis…</div>
    </div>
  )

  return (
    <div className="rounded-2xl border p-4 space-y-3">
      <h4 className="font-semibold">Quality Checks</h4>
      <div className="text-sm">Confidence: <span className="font-medium">{Math.round((result.confidence || 0) * 100)}%</span></div>
      {!!result.warnings?.length && (
        <div>
          <div className="text-sm font-medium mb-1">Warnings</div>
          <ul className="list-disc list-inside text-sm space-y-1">
            {result.warnings.map((w: string, i: number) => (<li key={i}>{w}</li>))}
          </ul>
        </div>
      )}
      {!!result.notes?.length && (
        <div>
          <div className="text-sm font-medium mb-1">Notes</div>
          <ul className="list-disc list-inside text-sm space-y-1">
            {result.notes.map((w: string, i: number) => (<li key={i}>{w}</li>))}
          </ul>
        </div>
      )}
    </div>
  )
}
