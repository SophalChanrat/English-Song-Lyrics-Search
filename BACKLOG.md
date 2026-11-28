# Backlog

Status values: `Todo` · `In progress` · `Review` · `Done`. Update the status in your PR.

## How we work

- One branch per task: `feat/<ID>-short-name` → pull request into `main`.
- The assigned reviewer approves, tests pass, then merge. Never push directly to `main`.
- **Reviewers** (a cycle, so everyone also learns another part of the system):

| Author | Reviewer |
|---|---|
| Sophal Chanrat | Sithav Seavthean |
| Sithav Seavthean | Te Chhenghab |
| Te Chhenghab | Kuy Poly |
| Kuy Poly | Seng Darong |
| Seng Darong | Sophal Chanrat |

## Shared contracts

Agree on these in Sprint 0 so frontend, ranking and data work can go on in parallel.
Change them only with a PR that every affected owner approves.

**Corpus record** — `data/processed/corpus.jsonl`, one song per line:

```json
{"id": 123, "title": "...", "artist": "...", "year": 2015, "tag": "pop", "views": 1500000, "lyrics": "..."}
```

**API**

`GET /api/search?q=...&method=bm25|tfidf|boolean&genre=...&year_from=...&year_to=...&page=1`

```json
{
  "query": "...", "corrected_query": null, "method": "bm25",
  "total": 120, "page": 1, "pages": 12, "took_ms": 8.4,
  "results": [
    {"id": 123, "title": "...", "artist": "...", "year": 2015, "tag": "pop",
     "views": 1500000, "rank": 1, "score": 12.3, "snippet": "...<mark>word</mark>..."}
  ]
}
```

`GET /api/song/{id}?q=...` → the song fields plus `lyrics_html` (query words wrapped in `<mark>`). 404 if the id is unknown.

`GET /api/info` → `{"songs": 20000, "genres": ["country", "pop", "rap", "rb", "rock"]}`

## Sprint 0 – Setup

| ID | Task | Owner | Depends on | Done when | Status |
|---|---|---|---|---|---|
| S-01 | Create repo, README, backlog; invite the 4 collaborators; protect `main` (PR + 1 review) | Sophal | – | everyone can open a PR | In progress |
| S-02 | FastAPI skeleton in `backend/`: `requirements.txt`, `GET /api/health`, pytest set up, run steps in README | Seng | S-01 | `uvicorn` runs and 1 test passes | Todo |
| S-03 | React (Vite) app in `frontend/`: router with `/` and `/song/:id`, dev proxy `/api` → `127.0.0.1:8000`, run steps in README | Sophal | S-01 | `npm run dev` shows both routes | Todo |

## Sprint 1 – Data, text processing, metrics

| ID | Task | Owner | Depends on | Done when | Status |
|---|---|---|---|---|---|
| DA-01 | Kaggle download script and written steps to get `song_lyrics.csv` into `data/raw/` | Te | S-02 | raw CSV downloaded by following the steps | Todo |
| DA-02 | Read the CSV in chunks; keep English songs from 1960–2024; drop genre "misc"; keep the 20,000 most viewed; write `corpus.jsonl` | Te | DA-01 | file matches the corpus contract | Todo |
| DA-03 | Clean lyrics: remove section labels like `[Chorus]` / `[Verse 2]` and annotations; drop very short lyrics | Sithav | DA-02 | unit tests on sample lyrics | Todo |
| DA-04 | Merge live / remix / remastered copies of the same song (normalized title + artist) | Sithav | DA-02 | unit tests; number of merged duplicates reported in the PR | Todo |
| DA-05 | Hand-check 100 random songs (language, year, genre, leftover noise); list problems in the PR | Sophal | DA-03, DA-04 | each problem fixed or noted | Todo |
| TX-01 | Tokenizer (lowercase, punctuation, contractions), stop-word removal, Porter stemming | Kuy | S-02 | unit tests | Todo |
| EV-01 | MRR and Success@k functions | Seng | S-02 | unit tests with hand-worked examples | Todo |

## Sprint 2 – Index, ranking, UI with mock data

| ID | Task | Owner | Depends on | Done when | Status |
|---|---|---|---|---|---|
| IX-01 | Inverted index: separate postings for lyrics / title / artist, word positions, document lengths; build script; save and load | Kuy | TX-01, DA-02 | builds on the full corpus; tests pass | Todo |
| RK-01 | Boolean AND retrieval, results ordered by views | Seng | IX-01 | tests | Todo |
| RK-02 | TF-IDF ranking: `(1 + log tf) × log(N / df)`, cosine normalized | Te | IX-01 | tests | Todo |
| RK-03 | BM25 with `k1` and `b`; title and artist matches weighted higher than lyrics | Te | IX-01 | tests | Todo |
| RK-04 | Phrase re-ranking: bonus when the query words appear next to each other in the lyrics | Te | IX-01 | tests | Todo |
| RK-05 | Result snippet and highlighting of query words in lyrics | Sithav | IX-01 | tests | Todo |
| EV-02 | Write 30 test queries, each with its one correct song (about ⅓ exact, ⅓ with a word changed, ⅓ with a word missing) | Seng | DA-02 | `backend/eval/queries.json` committed | Todo |
| FE-01 | Search page: search box, method select, result cards, pagination — using mock JSON that follows the contract | Sophal | S-03 | works with mock data | Todo |
| FE-02 | Song page: lyrics with highlights, back link, "not found" state — mock data | Sithav | S-03 | works with mock data | Todo |

## Sprint 3 – API and integration

| ID | Task | Owner | Depends on | Done when | Status |
|---|---|---|---|---|---|
| SP-01 | Spelling correction: fix query words not in the vocabulary using edit distance | Kuy | IX-01 | tests; corrected query returned as "did you mean" | Todo |
| API-01 | `SearchEngine` class: ranking method choice, genre / year filters, pagination, snippets | Seng | RK-01 – RK-05 | tests | Todo |
| API-02 | FastAPI endpoints `/api/search`, `/api/song/{id}`, `/api/info`; clear error message when the index is missing | Kuy | API-01 | responses match the API contract | Todo |
| FE-03 | Genre and year filters, "did you mean", result count and search time; switch from mock data to the real API | Sophal | FE-01, API-02 | search page works end to end | Todo |
| FE-04 | Loading / empty / error states, mobile layout, keyboard use on both pages | Sithav | FE-01, FE-02 | checked at 375 px width | Todo |

## Sprint 4 – Evaluation and delivery

| ID | Task | Owner | Depends on | Done when | Status |
|---|---|---|---|---|---|
| EV-03 | Compare Boolean / TF-IDF / BM25 (MRR, Success@10); grid search over `k1` and `b`; set the best values as defaults | Seng | EV-01, EV-02, API-01 | `backend/eval/results.md` committed | Todo |
| EV-04 | Ablation: with and without stemming, phrase re-ranking, spelling correction | Kuy | EV-03 | table added to `results.md` | Todo |
| EV-05 | Failure analysis: every query whose correct song is not in the top 10, and why | Te | EV-03 | section added to `results.md` | Todo |
| DOC-01 | Final report: each owner writes the section for their part, Sophal edits it into one document | All (Sophal leads) | EV-03 | report submitted | Todo |
| DOC-02 | Slides and demo script; one full rehearsal | Sophal, Sithav | DOC-01 | rehearsal done | Todo |

## Stretch (only if time is left)

- Similar songs on the song page
- More songs by the same artist
- Khmer version of the search engine (mentioned in the proposal)

## Load per member

| Member | Tasks |
|---|---|
| Sophal Chanrat | S-01, S-03, DA-05, FE-01, FE-03, DOC-01 (lead), DOC-02 |
| Te Chhenghab | DA-01, DA-02, RK-02, RK-03, RK-04, EV-05 |
| Sithav Seavthean | DA-03, DA-04, RK-05, FE-02, FE-04, DOC-02 |
| Kuy Poly | TX-01, IX-01, SP-01, API-02, EV-04 |
| Seng Darong | S-02, EV-01, RK-01, EV-02, API-01, EV-03 |
