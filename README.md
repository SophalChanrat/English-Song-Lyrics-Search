# English Song Lyrics Search

Team 2 (Group 4), Information Web Retrieval Analytics, CADT. Lecturer: Mr. Natt Korat.

People often remember a line or two from a song but not its title or artist. Type a line you
remember (even with a word missing or misheard), an artist name or a topic, and get a ranked
list of songs with title, artist, year and genre.

The inverted index and the ranking methods (Boolean, TF-IDF, BM25) are written by us in plain
Python. We compare them with MRR and Success@10 on about 30 test queries.

## Team

| Member | Main area |
|---|---|
| Sophal Chanrat | Coordination, repository, React search page, TF-IDF ranking, report and slides |
| Te Chhenghab | Data collection, BM25 ranking |
| Sithav Seavthean | Data cleaning, snippets and highlighting, React song page |
| Kuy Poly | Text processing, inverted index, search engine and API endpoints |
| Seng Darong | FastAPI setup, Boolean retrieval, evaluation |

## Stack

- **Backend:** Python 3.10+, FastAPI
- **Frontend:** React (Vite)
- **Data:** [Genius Song Lyrics](https://www.kaggle.com/datasets/carlosgdcj/genius-song-lyrics-with-language-information) on Kaggle, sampled to about 20,000 English songs

## Folder layout

```
backend/    FastAPI app, search engine (text processing, index, rankers), data scripts, eval, tests
frontend/   React app (search page and song page)
```

## Setup

- Backend (Python 3.10+), from `backend/`:
  ```
  python -m venv .venv
  .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
  pip install -r requirements.txt
  uvicorn app.main:app --reload --port 8000   # http://127.0.0.1:8000/api/health
  pytest
  ```
- Search index: with `data/processed/corpus.jsonl` in place, run `python -m scripts.build_index` from `backend/`
  (writes `data/processed/index.pkl`; run it again after the corpus or the tokenizer changes).
  Put new code in `backend/app/` and tests in `backend/tests/`.
- Frontend: `cd frontend`, `npm install`, `npm run dev` → http://localhost:5173 (`/api` is proxied to `127.0.0.1:8000`).

The lyrics are copyrighted. `data/` is in `.gitignore`: use the dataset for this course only and
never commit or publish it.

## Workflow

1. Pick your task from the team backlog and set it to `In progress`.
2. Create a branch: `git checkout -b feat/<ID>-short-name` (for example `feat/TX-01-tokenizer`).
3. Commit, push, and open a pull request into `main`.
4. Your assigned reviewer approves; tests must pass.
5. Merge, then set the task to `Done`.

Never push directly to `main`.
