import { Link, useParams } from 'react-router-dom'

// The song-page classes (.song-head, .facts, .song-body, .lyrics, .side) are ready in index.css.
export default function SongPage() {
  const { id } = useParams()
  return (
    <div className="page">
      <header className="top">
        <Link className="brand" to="/">Lyric<span>Finder</span></Link>
      </header>
      <main>
        <Link className="back" to="/">Back to search</Link>
        <div className="song-head">
          <h1>Song {id}</h1>
        </div>
      </main>
    </div>
  )
}
