"use client"
import React from "react"
import ReactMarkdown, { Components } from "react-markdown"
import remarkGfm from "remark-gfm"

type Statute = {
  section?: string
  description?: string
  offense?: string
  punishment?: string
  text?: string
}

type Precedent = {
  title?: string
  url?: string
  summary?: string
}

interface DraftViewerProps {
  draft: string
  statutes: Statute[]
  precedents: Precedent[]
}

export function DraftViewer({ draft, statutes, precedents }: DraftViewerProps) {
  const markdownComponents: Components = {
    h1: ({ node, ...props }) => <h1 className="font-bold text-2xl mt-4 mb-2" {...props} />,
    h2: ({ node, ...props }) => <h2 className="font-bold text-xl mt-4 mb-2" {...props} />,
    h3: ({ node, ...props }) => <h3 className="font-bold text-lg mt-3 mb-2" {...props} />,
    strong: ({ node, ...props }) => <strong className="font-semibold" {...props} />,
    p: ({ node, ...props }) => <p className="leading-relaxed mb-2" {...props} />,
    li: ({ node, ...props }) => <li className="leading-relaxed mb-1" {...props} />,
    table: ({ node, ...props }) => <table className="table-auto border border-gray-300 dark:border-gray-700 w-full mb-4" {...props} />,
    th: ({ node, ...props }) => <th className="border border-gray-300 dark:border-gray-700 px-2 py-1 text-left bg-gray-100 dark:bg-gray-800" {...props} />,
    td: ({ node, ...props }) => <td className="border border-gray-300 dark:border-gray-700 px-2 py-1" {...props} />,
    pre: (props: any) => (
      <pre className="whitespace-pre-wrap break-words bg-gray-100 dark:bg-gray-800 p-2 rounded overflow-x-auto" {...props} />
    ),
    code: (props: any) => {
      if (props.inline) {
        return <code className="bg-gray-100 dark:bg-gray-800 px-1 rounded" {...props} />
      }
      return (
        <pre className="bg-gray-100 dark:bg-gray-800 p-2 rounded overflow-x-auto">
          {typeof props.children === "string" ? props.children : ""}
        </pre>
      )
    },
  }

  return (
    <div className="space-y-6">
      {/* Draft */}
      <div className="rounded-2xl border p-4 bg-white dark:bg-slate-900 shadow-sm">
        <h3 className="text-xl font-semibold mb-3">Draft</h3>
        <article className="prose dark:prose-invert max-w-none whitespace-pre-wrap break-words">
          <ReactMarkdown remarkPlugins={[remarkGfm]} components={markdownComponents}>
            {draft || "No draft available."}
          </ReactMarkdown>
        </article>
      </div>

      {/* Statutes & Precedents */}
      <div className="grid md:grid-cols-2 gap-4">
        <div className="rounded-2xl border p-4 bg-white dark:bg-slate-900 shadow-sm">
          <h4 className="font-semibold mb-2">Statutes</h4>
          <ul className="space-y-2 text-sm">
            {statutes.length
              ? statutes.map((s, i) => (
                  <li key={i} className="p-2 rounded-xl bg-slate-50 dark:bg-slate-800">
                    <div className="font-medium">Section {s.section || "—"}</div>
                    <div className="opacity-80">{s.description || s.text || "No description available."}</div>
                    <div className="opacity-70">
                      Offense: {s.offense || "—"} · Punishment: {s.punishment || "—"}
                    </div>
                  </li>
                ))
              : <li className="opacity-70">No statutes available.</li>}
          </ul>
        </div>

        <div className="rounded-2xl border p-4 bg-white dark:bg-slate-900 shadow-sm">
          <h4 className="font-semibold mb-2">Precedents</h4>
          <ul className="space-y-2 text-sm">
            {precedents.length
              ? precedents.map((p, i) => (
                  <li key={i} className="p-2 rounded-xl bg-slate-50 dark:bg-slate-800">
                    <a
                      className="text-primary font-medium"
                      href={p.url || "#"}
                      target="_blank"
                      rel="noreferrer"
                    >
                      {p.title || p.url || "Unnamed Case"}
                    </a>
                    {p.summary && (
                      <div className="opacity-80 mt-1 whitespace-pre-wrap break-words">
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>{p.summary}</ReactMarkdown>
                      </div>
                    )}
                  </li>
                ))
              : <li className="opacity-70">No precedents available.</li>}
          </ul>
        </div>
      </div>
    </div>
  )
}
