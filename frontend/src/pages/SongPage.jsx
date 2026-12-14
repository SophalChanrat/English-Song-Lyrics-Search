import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { getSong } from '../api.js'
import ErrorMessage from '../components/ErrorMessage.jsx'

const GENRE_NAMES = { pop: 'Pop', rap: 'Hip-hop', rock: 'Rock', rb: 'R&B', country: 'Country', misc: 'Other' }

function SongList({ title, songs, showArtist }) {
  if (!songs?.length) return null
  return (
    <section>
      <h2>{title}</h2>
      <ul>
        {songs.map((s) => (
          <li key={s.id}>
            <Link to={`/song/${s.id}`}>
              <b>{s.title}</b>
              <span>{showArtist && `${s.artist}, `}{s.year}</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  )
}

export default function SongPage() {
  const { id } = useParams()
  const [params] = useSearchParams()
  const q = params.get('q') ?? ''
  const navigate = useNavigate()

  // undefined = loading, null = not found
  const [song, setSong] = useState(undefined)
  const [error, setError] = useState(null)
  const [attempt, setAttempt] = useState(0) // "Try again" adds 1 to repeat the request
  const lyricsRef = useRef(null)

  useEffect(() => {
    setSong(undefined)
    setError(null)
    if (!/^\d+$/.test(id)) return setSong(null) // ids are numbers, so /song/abc cannot exist
    let stale = false
    getSong(id, q).then(
      (s) => !stale && setSong(s),
      (e) => !stale && setError(e.message),
    )
    return () => { stale = true }
  }, [id, q, attempt])

  useEffect(() => {
    if (!song) return
    const previous = document.title
    document.title = `${song.title} by ${song.artist} · Lyric Finder`
    return () => { document.title = previous }
  }, [song])

  // Jump to the first matched word, so a line found in the middle of a long song is on screen.
  useEffect(() => {
    lyricsRef.current?.querySelector('mark')?.scrollIntoView({ block: 'center' })
  }, [song])

  // Going back in history restores the exact results page (method, page); a direct visit falls back to a link.
  const backTo = q ? `/?q=${encodeURIComponent(q)}` : '/'
  const goBack = (e) => {
    if (window.history.state?.idx > 0) {
      e.preventDefault()
      navigate(-1)
    }
  }

  return (
    <div className="page">
      <header className="top">
        <Link className="brand" to="/">Lyric<span>Finder</span></Link>
      </header>
      <main>
        <Link className="back" to={backTo} onClick={goBack}>
          {q ? 'Back to results' : 'Back to search'}
        </Link>

        {error && (
          <ErrorMessage title="The song did not load" detail={error} onRetry={() => setAttempt(attempt + 1)} />
        )}
        {song === undefined && !error && (
          <div className="skeleton" role="status" aria-label="Loading the song">
            <div className="song"><i /><i /></div>
            <div><i /><i /><i /><i /><i /></div>
          </div>
        )}

        {song === null && (
          <div className="empty">
            <h2>Song not found</h2>
            <p>There is no song with id {id}. It may have been removed from the corpus.</p>
          </div>
        )}

        {song && (
          <article>
            <div className="song-head">
              <h1>{song.title}</h1>
              <p className="by">by {song.artist}</p>
            </div>

            <dl className="facts">
              <div><dt>Year</dt><dd>{song.year}</dd></div>
              <div><dt>Genre</dt><dd>{GENRE_NAMES[song.tag] ?? song.tag}</dd></div>
              {song.views != null && <div><dt>Views on Genius</dt><dd>{song.views.toLocaleString()}</dd></div>}
              {song.genius_url && (
                <div><dt>Source</dt><dd><a href={song.genius_url} target="_blank" rel="noopener noreferrer">Open on Genius</a></dd></div>
              )}
            </dl>

            <div className="song-body">
              {/* The backend escapes lyrics and adds only <mark> tags (contract 1.4). */}
              <p className="lyrics" ref={lyricsRef} dangerouslySetInnerHTML={{ __html: song.lyrics_html }} />
              {(song.more_by_artist?.length > 0 || song.similar?.length > 0) && (
                <aside className="side">
                  <SongList title={`More by ${song.artist}`} songs={song.more_by_artist} />
                  <SongList title="Songs with similar words" songs={song.similar} showArtist />
                </aside>
              )}
            </div>
          </article>
        )}
      </main>
    </div>
  )
}
