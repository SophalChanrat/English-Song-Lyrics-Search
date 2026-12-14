import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { searchSongs } from '../api.js'
import ErrorMessage from '../components/ErrorMessage.jsx'

const METHODS = [
  ['bm25', 'BM25'],
  ['tfidf', 'TF-IDF'],
  ['boolean', 'Boolean'],
]
const EXAMPLES = ['rain on my window', 'leaving home tonight', 'dancing in the dark']
const GENRE_NAMES = { pop: 'Pop', rap: 'Hip-hop', rock: 'Rock', rb: 'R&B', country: 'Country', misc: 'Other' }

export default function SearchPage() {
  // Search state lives in the URL so "back" from a song page restores the results.
  const [params, setParams] = useSearchParams()
  const q = params.get('q') ?? ''
  // A hand-edited URL may hold an unknown method or page, which the API rejects: use the defaults instead.
  const method = METHODS.some(([value]) => value === params.get('method')) ? params.get('method') : 'bm25'
  const page = Math.max(1, Math.trunc(Number(params.get('page'))) || 1)

  const [input, setInput] = useState(q)
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [attempt, setAttempt] = useState(0) // "Try again" adds 1 to repeat the search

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
  }, [q, method, page, attempt])

  const go = (changes) => setParams({ q, method, page: 1, ...changes })
  const turnPage = (p) => { go({ page: p }); scrollTo(0, 0) }

  return (
    <div className="page">
      <header className="top">
        <Link className="brand" to="/">Lyric<span>Finder</span></Link>
      </header>

      <main>
        {!q && (
          <div className="hero">
            <h1>Which song was that?</h1>
            <p>Type the line you remember. A missing word or a typo is fine. An artist name or a topic works too.</p>
          </div>
        )}

        <form
          className="searchbar"
          role="search"
          onSubmit={(e) => {
            e.preventDefault()
            if (input.trim()) go({ q: input.trim() })
          }}
        >
          <input
            type="search"
            autoComplete="off"
            autoFocus
            maxLength={500}
            aria-label="Lyrics, title or artist"
            placeholder="a line you remember…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button type="submit">Find the song</button>
        </form>

        {!q && (
          <div className="examples">
            Try{' '}
            {EXAMPLES.map((text) => (
              <button key={text} type="button" onClick={() => go({ q: text })}>{text}</button>
            ))}
          </div>
        )}

        {q && (
          <div className="controls">
            <span className="methods" role="group" aria-label="Ranking method">
              {METHODS.map(([value, label]) => (
                <button key={value} type="button" aria-pressed={value === method} onClick={() => go({ method: value })}>
                  {label}
                </button>
              ))}
            </span>
          </div>
        )}

        <p className="status" aria-live="polite">
          {q && !data && !error && 'Searching…'}
          {data && <><strong>{data.total.toLocaleString()}</strong> {data.total === 1 ? 'song' : 'songs'} in {data.took_ms} ms</>}
        </p>

        {q && !data && !error && (
          <div className="skeleton results" aria-hidden="true">
            {[1, 2, 3, 4].map((n) => <div key={n}><i /><i /><i /></div>)}
          </div>
        )}

        {error && (
          <ErrorMessage title="The search did not work" detail={error} onRetry={() => setAttempt(attempt + 1)} />
        )}

        {data && (
          <ol className="results">
            {data.total === 0 && (
              <li className="empty">
                <h2>No song matches “{q}”</h2>
                <p>
                  {method === 'boolean'
                    ? 'Boolean search needs every word to be in the song. Try fewer words, or switch to BM25.'
                    : 'Check the spelling or use fewer words.'}
                </p>
              </li>
            )}
            {data.total > 0 && data.results.length === 0 && (
              <li className="empty">
                <h2>There is no page {page}</h2>
                <p>This search has {data.pages} {data.pages === 1 ? 'page' : 'pages'} of results.</p>
                <button type="button" className="action" onClick={() => turnPage(1)}>Go to the first page</button>
              </li>
            )}
            {data.results.map((r) => (
              <li key={r.id}>
                <Link className="card" to={`/song/${r.id}?q=${encodeURIComponent(q)}`}>
                  <span className="rank">{r.rank}</span>
                  <span>
                    {/* The backend escapes lyrics and adds only <mark> tags (contract 1.4). */}
                    <p className="snippet" dangerouslySetInnerHTML={{ __html: r.snippet }} />
                    <span className="title">{r.title}</span> <span className="artist">by {r.artist}</span>
                    <span className="meta">
                      <span>{r.year}</span>
                      <span className="genre">{GENRE_NAMES[r.tag] ?? r.tag}</span>
                      <span>score {r.score}</span>
                    </span>
                  </span>
                </Link>
              </li>
            ))}
          </ol>
        )}

        {data?.pages > 1 && data.results.length > 0 && (
          <nav className="pager" aria-label="Result pages">
            <button type="button" disabled={page <= 1} onClick={() => turnPage(page - 1)}>Previous</button>
            <span>Page {data.page} of {data.pages}</span>
            <button type="button" disabled={page >= data.pages} onClick={() => turnPage(page + 1)}>Next</button>
          </nav>
        )}
      </main>
    </div>
  )
}
