# DA-04: corpus check

On `corpus.jsonl` (20,000 songs), 14 Dec.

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
| Megamixes / cyphers up to 13,874 words (`Who Run It/Bring It Back/Look Alive Megamix`, `The Rap Monument`) | 25 over 2,500 words | Real songs. They match almost every Boolean query |
