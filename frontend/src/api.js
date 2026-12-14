import { mockSearch, mockSong } from './mock.js'

// true = fake data from mock.js, for working on the frontend without the backend.
const USE_MOCK = false

// filters: { genre, year_from, year_to }; empty ones are left out of the request.
export async function searchSongs(q, method, page, filters = {}) {
  if (USE_MOCK) return mockSearch(q, method, page)
  const set = Object.entries(filters).filter(([, v]) => v)
  const res = await fetch(`/api/search?${new URLSearchParams({ q, method, page, ...Object.fromEntries(set) })}`)
  if (!res.ok) throw new Error(`Search failed (${res.status})`)
  return res.json()
}

// Returns null when the song does not exist (API answers 404).
export async function getSong(id, q) {
  if (USE_MOCK) return mockSong(id, q)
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
