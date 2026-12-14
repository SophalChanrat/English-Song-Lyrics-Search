from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query

from app.engine import SearchEngine

DATA = Path(__file__).resolve().parents[2] / "data/processed"


@lru_cache(maxsize=1)
def load_engine():
    return SearchEngine.from_files(DATA / "index.pkl", DATA / "corpus.jsonl")


def get_engine():
    try:
        return load_engine()
    except FileNotFoundError as e:
        raise HTTPException(503, f"Search data is missing: {Path(e.filename).name} (see README, Setup)")


@asynccontextmanager
async def lifespan(app):
    try:
        load_engine()  # load at startup so the first search is not slow
    except FileNotFoundError:
        pass  # /api/health still works; search answers 503
    yield


app = FastAPI(title="English Song Lyrics Search", lifespan=lifespan)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/info")
def info(engine: SearchEngine = Depends(get_engine)):
    return {"songs": engine.index["N"], "genres": engine.genres()}


@app.get("/api/search")
def search(q: str = Query(max_length=500), method: Literal["bm25", "tfidf", "boolean"] = "bm25",
           page: int = Query(1, ge=1), genre: str | None = Query(None, max_length=40),
           year_from: int | None = Query(None, ge=1900, le=2100), year_to: int | None = Query(None, ge=1900, le=2100),
           engine: SearchEngine = Depends(get_engine)):
    return engine.search(q, method, page, genre, year_from, year_to)


@app.get("/api/song/{song_id}")
def song(song_id: int, q: str = Query("", max_length=500), engine: SearchEngine = Depends(get_engine)):
    found = engine.song(song_id, q)
    if found is None:
        raise HTTPException(404, "Song not found")
    return found
