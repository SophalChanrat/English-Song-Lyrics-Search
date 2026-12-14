# DA-04 and QA-01: corpus and ranking checks

On `corpus.jsonl` (20,000 songs) and the index built from it, 14 Dec.

## DA-04: corpus hand check

30 random songs (`random.Random(4).sample`) read by hand, plus an automated scan of all 20,000.

**Fine:** contract 1.1 fields on every record, 20,000 unique ids, years 1960–2023, all 30 hand-checked songs
English with plausible years, no `[Chorus]` labels or Genius "Embed" / "You might also like" footers left,
no translation pages ("Genius" artists left are real: boygenius, Weird Genius, Perfume Genius).

**Fixed** (in `scripts/clean.py` and `scripts/make_sample.py`, with tests). **They take effect when the corpus is
rebuilt** (`python -m scripts.build_corpus`, then `python -m scripts.build_index`; needs the Genius CSV). Checked by
running the new rules over the current corpus: 87 more copies merged (every pair checked by hand), labels removed from
21 songs and no lyric lines lost.

| Problem | Songs | Fix |
|---|---|---|
| Artist is `<title> Lyrics - <artists>` (`My Shot Lyrics - Lin-Manuel Miranda, ...`): title words get artist weight, card shows the title twice | 229 | Keep the part after ` Lyrics - ` |
| Same song under a different artist line-up: `bad guy` (Billie Eilish) and `bad guy` (Billie Eilish & Justin Bieber) | 22 pairs | Copies merge on the lead artist (before `&`, `,`, `feat.`); covers by another artist stay |
| Remix / version copies with extra words: `Shape of You Stormzy Remix`, `Pop Style Single Version`, `Love Story Taylors Version` | 65 | A trailing `Version` counts as a copy marker; a copy's title is cut to the longest word prefix that is another song's title by the same lead artist |
| Empty title (the original was only symbols) | 2 | Song dropped |
| Genius notes as first line: `Lyrics from Snippets`, `Lyrics from live performances` | 6 | Removed |
| `(Chorus)` labels in round brackets; cast labels over two lines, `[USNAVI/BENNY/
GRAFFITI PETE]` | 15 | Removed. Multi-line `[...]` in lower case is sung backing vocals and is kept |

**Listed, not fixed:**

| Problem | Songs | Why not fixed |
|---|---|---|
| Accents and punctuation missing in the dataset: `Beyonc`, `Mtley Cre`, `Me Myself I`; artists like `SHAUN ()`, `V ()` | many | Lost in the source data; search still works (`beyonce` and `beyonc` give the same term) |
| Genius year / tag are sometimes off: `Crying Lightning` 2006 (released 2009), Bob Marley tagged `rock` | a few | Source data |
| Some lyrics are partly Korean / Japanese (BTS, BLACKPINK, Keith Ape): 5–17 % non-Latin letters | 24 | Mostly English, so kept |
| Megamixes / cyphers up to 13,874 words (`Who Run It/Bring It Back/Look Alive Megamix`, `The Rap Monument`) | 25 over 2,500 words | Real songs. They match almost every Boolean query (see QA-01) |

## QA-01: top 5 of 10 queries per method

Each query has one correct song; the table gives its rank (– = not returned).

| Query | What it tests | Boolean | TF-IDF | BM25 |
|---|---|---|---|---|
| is this the real life is this just fantasy | famous lyric line | 1 | 123 | 28 |
| cash rules everything around me | lyric line, title is an acronym (C.R.E.A.M.) | 2 | 4 | 2 |
| you only get one shot do not miss your chance to blow | long lyric line | 1 | 6 | 1 |
| hello from the other side | lyric line of common words | 1 | 7 | 1 |
| let it be | title made only of stop words | 367 | 14 | 1 |
| bohemian rapsody | misspelled title | – | 3 | 3 |
| shape of you | title, a remix copy exists | 1 | 7 | 3 |
| halo beyonce | title + accented artist | 1 | 1 | 1 |
| smells like teen spirit nirvana | title + artist | 1 | 11 | 1 |
| sweet dreams are made of these | lyric with a word changed | 5 | 1 | 1 |

BM25 is first 6/10, top 3 9/10. All queries answer in under 25 ms.

**Bugs found:** the artist-field one above (it put `Downtown Lyrics - Macklemore` in the top 5 for "hello from the other
side"). No bug found in the rankers themselves: every odd result below follows from the method or the tokenizer.

**Expected behaviour, listed for the report:**

- **Word order is ignored.** "is this the real life is this just fantasy" keeps only `real life fantasi` (the rest are
  stop words), so BM25 ranks songs that repeat "fantasy" first and Bohemian Rhapsody 28th. Boolean wins here because
  it needs every word. Fix = phrase re-ranking (nice to have).
- **Stop words can erase a title.** "shape of you" becomes `shape`, so Sting's short `Shape of My Heart` (shape ×8 in
  116 words) beats Ed Sheeran (×6 in 322 words). Same reason TF-IDF ranks "let it be" 14th.
- **TF-IDF has no field weights** and cosine favours short songs, so songs titled "Fantasy" / "Hello" fill its top 5;
  title + artist queries (Nirvana) come 11th. BM25 weights title and artist ×2 and gets them 1st.
- **Boolean orders by views, not by match**, so huge megamixes and popular songs (`Rap God`, `WAP`) lead common-word
  queries; and one typo returns nothing ("bohemian rapsody").
- **No spelling correction:** "rapsody" matches the artist `Rapsody` first.
