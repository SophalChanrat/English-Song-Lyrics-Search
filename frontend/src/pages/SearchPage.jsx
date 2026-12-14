import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { getInfo, searchSongs } from '../api.js'
import ErrorMessage from '../components/ErrorMessage.jsx'

const METHODS = [
  ['bm25', 'BM25'],
  ['tfidf', 'TF-IDF'],
  ['boolean', 'Boolean'],
]
const EXAMPLES = ['rain on my window', 'leaving home tonight', 'dancing in the dark']
const GENRE_NAMES = { pop: 'Pop', rap: 'Hip-hop', rock: 'Rock', rb: 'R&B', country: 'Country', misc: 'Other' }
const YEARS = [1960, 2024] // the corpus covers these years

// A year from the URL, or '' when it is not one the API accepts.
const year = (v) => (/^\d{4}$/.test(v ?? '') && v >= 1900 && v <= 2100 ? v : '')

function views(n) {
  if (n >= 1e6) return (n / 1e6).toFixed(1).replace(/\.0$/, '') + 'M views'
  if (n >= 1e3) return Math.round(n / 1e3) + 'K views'
  return n + ' views'
}

// Searches when the year is committed (Enter or leaving the box), not on every key.
function YearInput({ label, placeholder, value, onCommit }) {
  const [text, setText] = useState(value)
  useEffect(() => setText(value), [value])
  const commit = () => text !== value && onCommit(text)
  return (
    <input
      type="number" min={YEARS[0]} max={YEARS[1]} placeholder={placeholder} aria-label={label}
      value={text} onChange={(e) => setText(e.target.value)} onBlur={commit}
      onKeyDown={(e) => e.key === 'Enter' && commit()}
    />
  )
}

export default function SearchPage() {
  // Search state lives in the URL so "back" from a song page restores the results.
  const [params, setParams] = useSearchParams()
  const q = params.get('q') ?? ''
  // A hand-edited URL may hold an unknown method or page, which the API rejects: use the defaults instead.
  const method = METHODS.some(([value]) => value === params.get('method')) ? params.get('method') : 'bm25'
  const page = Math.max(1, Math.trunc(Number(params.get('page'))) || 1)
  const genre = (params.get('genre') ?? '').slice(0, 40)
  const yearFrom = year(params.get('year_from'))
  const yearTo = year(params.get('year_to'))

  const [input, setInput] = useState(q)
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [attempt, setAttempt] = useState(0) // "Try again" adds 1 to repeat the search
  const [info, setInfo] = useState(null) // { songs, genres }; the page works without it

  useEffect(() => { getInfo().then(setInfo, () => {}) }, [])

  useEffect(() => setInput(q), [q])

  useEffect(() => {
    setData(null)
    setError(null)
    if (!q) return
    let stale = false
    searchSongs(q, method, page, { genre, year_from: yearFrom, year_to: yearTo }).then(
      (d) => !stale && setData(d),
      (e) => !stale && setError(e.message),
    )
    return () => { stale = true }
  }, [q, method, page, genre, yearFrom, yearTo, attempt])

  // Empty filters are left out of the URL.
  const go = (changes) => {
    const next = { q, method, genre, year_from: yearFrom, year_to: yearTo, page: 1, ...changes }
    setParams(Object.fromEntries(Object.entries(next).filter(([, v]) => v)))
  }
  const shownQuery = data?.corrected_query || q
  const turnPage = (p) => { go({ page: p }); scrollTo(0, 0) }

  return (
    <div className="page">
      <header className="top">
        <Link className="brand" to="/">Lyric<span>Finder</span></Link>
        {info && <span className="count">{info.songs.toLocaleString()} songs</span>}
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
            <label>
              Genre
              <select value={genre} onChange={(e) => go({ genre: e.target.value })}>
                <option value="">All</option>
                {(info?.genres ?? []).map((g) => <option key={g} value={g}>{GENRE_NAMES[g] ?? g}</option>)}
              </select>
            </label>
            <label>
              Year
              <YearInput label="From year" placeholder="from" value={yearFrom} onCommit={(v) => go({ year_from: v })} />
              <YearInput label="To year" placeholder="to" value={yearTo} onCommit={(v) => go({ year_to: v })} />
            </label>
          </div>
        )}

        <p className="status" aria-live="polite">
          {q && !data && !error && 'Searching…'}
          {data && <><strong>{data.total.toLocaleString()}</strong> {data.total === 1 ? 'song' : 'songs'} in {data.took_ms} ms</>}
          {data?.corrected_query && <>. Showing results for <strong>{data.corrected_query}</strong></>}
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
                    : 'Check the spelling, use fewer words, or clear the genre and year filters.'}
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
                <Link className="card" to={`/song/${r.id}?q=${encodeURIComponent(shownQuery)}`}>
                  <span className="rank">{r.rank}</span>
                  <span>
                    {/* The backend escapes lyrics and adds only <mark> tags (contract 1.4). */}
                    <p className="snippet" dangerouslySetInnerHTML={{ __html: r.snippet }} />
                    <span className="title">{r.title}</span> <span className="artist">by {r.artist}</span>
                    <span className="meta">
                      <span>{r.year}</span>
                      <span className="genre">{GENRE_NAMES[r.tag] ?? r.tag}</span>
                      {r.views != null && <span>{views(r.views)}</span>}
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
