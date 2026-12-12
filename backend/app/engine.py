"""API-01: the search engine behind /api/search and /api/song/{id} (contract 1.4).

It holds the index (contract 1.3) and the lyrics in memory, so build one SearchEngine and reuse it.
"""
import html
import json
import time
from math import ceil

from app.boolean import boolean_search
from app.index import load_index
from app.tfidf import tfidf_norms, tfidf_search
from app.tokenizer import tokenize

PAGE_SIZE = 10
SNIPPET_WORDS = 20


def plain_snippet(lyrics, query):
    """The first words of the song, HTML-escaped. RK-04 replaces this with the part that matches `query`."""
    words = lyrics.split()
    text = " ".join(words[:SNIPPET_WORDS])
    return html.escape(text + ("..." if len(words) > SNIPPET_WORDS else ""))


def plain_lyrics_html(lyrics, query):
    """The whole lyrics, HTML-escaped. RK-04 replaces this to add <mark> around the words of `query`."""
    return html.escape(lyrics)


class SearchEngine:
    def __init__(self, index, lyrics):
        """index: contract 1.3. lyrics: {doc id: lyrics text}."""
        self.index = index
        self.lyrics = lyrics
        norms = tfidf_norms(index)  # one pass over the whole index, so not once per query
        # RK-03: add "bm25" here.
        self.rankers = {
            "boolean": lambda q: boolean_search(index, q, tokenize),
            "tfidf": lambda q: tfidf_search(index, q, tokenize, norms),
        }

    @classmethod
    def from_files(cls, index_path, corpus_path):
        index = load_index(index_path)
        with open(corpus_path, encoding="utf-8") as f:
            lyrics = {song["id"]: song["lyrics"] for song in map(json.loads, f)}
        if lyrics.keys() != index["docs"].keys():
            raise ValueError("index and corpus hold different songs: run python -m scripts.build_index")
        return cls(index, lyrics)

    def search(self, query, method="bm25", page=1):
        start = time.perf_counter()
        if method not in self.rankers:  # only BM25 can be missing: answer with TF-IDF and say so
            method = "tfidf"
        ranked = self.rankers[method](query)
        first = (page - 1) * PAGE_SIZE
        results = []
        for rank, (doc_id, score) in enumerate(ranked[first:first + PAGE_SIZE], first + 1):
            doc = self.index["docs"][doc_id]
            results.append({
                "id": doc_id, "title": doc["title"], "artist": doc["artist"], "year": doc["year"],
                "tag": doc["tag"], "rank": rank, "score": round(score, 4),
                "snippet": plain_snippet(self.lyrics[doc_id], query),
            })
        return {
            "query": query, "method": method, "total": len(ranked), "page": page,
            "pages": ceil(len(ranked) / PAGE_SIZE),
            "took_ms": round((time.perf_counter() - start) * 1000, 1), "results": results,
        }

    def song(self, doc_id, query=""):
        """The song's fields plus lyrics_html, or None for an unknown id."""
        doc = self.index["docs"].get(doc_id)
        if doc is None:
            return None
        return {"id": doc_id, **doc, "lyrics_html": plain_lyrics_html(self.lyrics[doc_id], query)}
