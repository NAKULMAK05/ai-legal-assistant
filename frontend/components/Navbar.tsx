"use client"
import Link from 'next/link'
import { useEffect, useState } from 'react'
import { usePathname } from 'next/navigation'

export function Navbar() {
  const pathname = usePathname()
  const [dark, setDark] = useState(false)
  useEffect(() => {
    const saved = typeof window !== 'undefined' ? localStorage.getItem('theme-dark') : null
    const isDark = saved === '1'
    setDark(isDark)
    const root = document.documentElement
    if (isDark) root.classList.add('dark')
    else root.classList.remove('dark')
  }, [])
  useEffect(() => {
    const root = document.documentElement
    if (dark) {
      root.classList.add('dark')
      localStorage.setItem('theme-dark', '1')
    } else {
      root.classList.remove('dark')
      localStorage.setItem('theme-dark', '0')
    }
  }, [dark])

  const nav = [
    { href: '/', label: 'Home' },
    { href: '/dashboard', label: 'Dashboard' },
    { href: '/history', label: 'History' }
  ]

  return (
    <header className="sticky top-0 z-40 border-b bg-white/70 dark:bg-slate-900/70 backdrop-blur supports-[backdrop-filter]:bg-white/60 dark:supports-[backdrop-filter]:bg-slate-900/60">
      <div className="container mx-auto px-4 py-3 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2">
          <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-primary to-success text-white font-bold">AI</span>
          <span className="font-semibold">Legal Assistant</span>
        </Link>
        <nav className="flex items-center gap-1 text-sm">
          {nav.map(it => (
            <Link key={it.href} href={it.href} className={`px-3 py-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 ${pathname === it.href ? 'bg-slate-100 dark:bg-slate-800 font-medium' : ''}`}>
              {it.label}
            </Link>
          ))}
          <div className="mx-2 h-6 w-px bg-slate-200 dark:bg-slate-700" />
          <button onClick={() => setDark(x => !x)} className="px-3 py-2 rounded-xl border bg-white dark:bg-slate-800">
            {dark ? '☀️ Light' : '🌙 Dark'}
          </button>
        </nav>
      </div>
    </header>
  )
}
