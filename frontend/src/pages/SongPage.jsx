import { Link, useParams } from 'react-router-dom'

// Placeholder route: FE-02 (Sithav) builds the real song page.
export default function SongPage() {
  const { id } = useParams()
  return (
    <main className="mx-auto max-w-3xl px-4 py-6">
      <Link to="/" className="text-blue-700 hover:underline">← Back to search</Link>
      <h1 className="mt-4 text-2xl font-bold">Song {id}</h1>
    </main>
  )
}
