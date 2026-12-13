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

// Made-up placeholder text (never real lyrics). Includes & and < to check escaping.
const MOCK_LYRICS = `Walking home beneath the evening rain
Counting every window lit & every train
I said the words I meant to say <someday>
And watched them fall like paper far away

Oh, the query hums along the wire
A small light burning, never any higher
Oh, the query hums along the wire

Morning comes and folds the night in two
Every road I take still leads to you`

const escapeHtml = (s) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

// Same order as the backend (contract 1.4): escape the text first, then add <mark>.
function highlight(text, q) {
  const html = escapeHtml(text)
  const words = (q ?? '').toLowerCase().match(/[a-z0-9']+/g)
  if (!words) return html
  const pattern = words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')
  return html.replace(new RegExp(`\\b(${pattern})\\b`, 'gi'), '<mark>$1</mark>')
}

export function mockSong(id, q) {
  const song = songs.find((s) => s.id === Number(id))
  if (!song) return null // the real API answers 404
  const { score, snippet, ...fields } = song
  return { ...fields, views: 1_500_000 - (song.id - 100) * 37_000, lyrics_html: highlight(MOCK_LYRICS, q) }
}

export function mockSearch(q, method, page) {
  const pages = Math.ceil(songs.length / PAGE_SIZE)
  const results = songs
    .slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)
    .map((s, i) => ({ ...s, rank: (page - 1) * PAGE_SIZE + i + 1 }))
  return { query: q, method, total: songs.length, page, pages, took_ms: 1.2, results }
}
