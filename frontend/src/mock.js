// Made-up songs in the shape of contract 1.4. Never put real lyrics here: they are copyrighted.
const TAGS = ['pop', 'rock', 'rap', 'rb', 'country']
const PAGE_SIZE = 10

const songs = Array.from({ length: 23 }, (_, i) => ({
  id: 100 + i,
  title: `Sample Song ${i + 1}`,
  artist: `Artist ${(i % 7) + 1}`,
  year: 1970 + ((i * 7) % 54),
  tag: TAGS[i % TAGS.length],
  score: +(15 - i * 0.5).toFixed(2),
  snippet: '...a made-up line where the <mark>query</mark> word would be highlighted...',
}))

export function mockSearch(q, method, page) {
  const pages = Math.ceil(songs.length / PAGE_SIZE)
  const results = songs
    .slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)
    .map((s, i) => ({ ...s, rank: (page - 1) * PAGE_SIZE + i + 1 }))
  return { query: q, method, total: songs.length, page, pages, took_ms: 1.2, results }
}
