export async function searchSongs(q, method, page) {
  const res = await fetch(`/api/search?${new URLSearchParams({ q, method, page })}`)
  if (!res.ok) throw new Error(`Search failed (${res.status})`)
  return res.json()
}

// Returns null when the song does not exist (API answers 404).
export async function getSong(id, q) {
  const res = await fetch(`/api/song/${encodeURIComponent(id)}?${new URLSearchParams({ q: q ?? '' })}`)
  if (res.status === 404) return null
  if (!res.ok) throw new Error(`Could not load the song (${res.status})`)
  return res.json()
}

// { songs, genres } for the top bar and the genre filter.
export async function getInfo() {
  const res = await fetch('/api/info')
  if (!res.ok) throw new Error(`Could not load the song count (${res.status})`)
  return res.json()
}
