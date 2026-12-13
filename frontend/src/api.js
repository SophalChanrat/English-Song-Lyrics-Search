import { mockSearch, mockSong } from './mock.js'

// FE-03: set to false once API-01 is live.
const USE_MOCK = true

export async function searchSongs(q, method, page) {
  if (USE_MOCK) return mockSearch(q, method, page)
  const res = await fetch(`/api/search?${new URLSearchParams({ q, method, page })}`)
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
