import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { searchSongs } from '../api.js'

const METHODS = [
  ['bm25', 'BM25'],
  ['tfidf', 'TF-IDF'],
  ['boolean', 'Boolean'],
]

export default function SearchPage() {
  // Search state lives in the URL so "back" from a song page restores the results.
  const [params, setParams] = useSearchParams()
  const q = params.get('q') ?? ''
  const method = params.get('method') ?? 'bm25'
  const page = Number(params.get('page')) || 1

  const [input, setInput] = useState(q)
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => setInput(q), [q])

  useEffect(() => {
    setData(null)
    setError(null)
    if (!q) return
    let stale = false
    searchSongs(q, method, page).then(
      (d) => !stale && setData(d),
      (e) => !stale && setError(e.message),
    )
    return () => { stale = true }
  }, [q, method, page])

  const go = (changes) => setParams({ q, method, page: 1, ...changes })

  return (
    <main className="mx-auto max-w-3xl px-4 py-6 text-gray-900">
      <h1 className="mb-4 text-2xl font-bold">English Song Lyrics Search</h1>
      <form
        className="flex flex-wrap gap-2"
        onSubmit={(e) => {
          e.preventDefault()
          if (input.trim()) go({ q: input.trim() })
        }}
      >
        <input
          type="search"
          className="min-w-64 flex-1 rounded-md border border-gray-300 px-3 py-2"
          aria-label="Lyrics, title or artist"
          placeholder="Type a line you remember…"
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />
        <select className="rounded-md border border-gray-300 bg-white px-3 py-2" aria-label="Ranking method" value={method} onChange={(e) => go({ method: e.target.value })}>
          {METHODS.map(([value, label]) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>
        <button type="submit" className="rounded-md bg-gray-900 px-4 py-2 text-white">Search</button>
      </form>

      {error && <p role="alert" className="mt-4 text-red-700">{error}</p>}
      {q && !data && !error && <p className="mt-4 text-gray-500">Searching…</p>}

      {data && (
        <>
          <p className="mt-4 text-sm text-gray-500">
            {data.total} results in {data.took_ms} ms ({METHODS.find(([v]) => v === data.method)?.[1] ?? data.method})
          </p>
          <ol className="mt-2 space-y-3">
            {data.results.map((r) => (
              <li key={r.id} className="rounded-lg border border-gray-200 bg-white px-4 py-3">
                <Link to={`/song/${r.id}?q=${encodeURIComponent(q)}`} className="text-lg font-semibold text-blue-700 hover:underline">
                  {r.rank}. {r.title}
                </Link>
                <div className="text-sm text-gray-500">
                  {r.artist} · {r.year} · {r.tag} · score {r.score}
                </div>
                {/* The backend escapes lyrics and adds only <mark> tags (contract 1.4). */}
                <p className="mt-2" dangerouslySetInnerHTML={{ __html: r.snippet }} />
              </li>
            ))}
          </ol>
          {data.pages > 1 && (
            <nav className="mt-4 flex items-center justify-center gap-3" aria-label="Pages">
              <button className="rounded-md border border-gray-300 bg-white px-3 py-2 disabled:opacity-40" disabled={page <= 1} onClick={() => go({ page: page - 1 })}>← Previous</button>
              <span>Page {data.page} of {data.pages}</span>
              <button className="rounded-md border border-gray-300 bg-white px-3 py-2 disabled:opacity-40" disabled={page >= data.pages} onClick={() => go({ page: page + 1 })}>Next →</button>
            </nav>
          )}
        </>
      )}
    </main>
  )
}
