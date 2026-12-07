import { mockSearch } from './mock.js'

// FE-03: set to false once API-01 is live.
const USE_MOCK = true

export async function searchSongs(q, method, page) {
  if (USE_MOCK) return mockSearch(q, method, page)
  const res = await fetch(`/api/search?${new URLSearchParams({ q, method, page })}`)
  if (!res.ok) throw new Error(`Search failed (${res.status})`)
  return res.json()
}
