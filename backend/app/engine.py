"""API-01: the search engine behind /api/search and /api/song/{id} (contract 1.4).

It holds the index (contract 1.3) and the lyrics in memory, so build one SearchEngine and reuse it.
"""
import json
import time
from collections import Counter
from math import ceil, log

from app.bm25 import bm25_search
from app.boolean import boolean_search
from app.highlight import highlight, snippet
from app.index import load_index
from app.spell import SpellChecker
from app.tfidf import tfidf_norms, tfidf_search
from app.tokenizer import tokenize

PAGE_SIZE = 10
CARD = ("title", "artist", "year", "tag", "views")


class SearchEngine:
    def __init__(self, index, lyrics):
        """index: contract 1.3. lyrics: {doc id: lyrics text}."""
        self.index = index
        self.lyrics = lyrics
        norms = tfidf_norms(index)  # one pass over the whole index, so not once per query
        self.rankers = {
            "bm25": lambda q: bm25_search(index, q, tokenize),
            "boolean": lambda q: boolean_search(index, q, tokenize),
            "tfidf": lambda q: tfidf_search(index, q, tokenize, norms),
        }
        self.spell = SpellChecker(index["vocab"])
        docs = index["docs"]
        self.by_artist = {}  # lowercase artist -> doc ids, most viewed first
        for doc_id in sorted(docs, key=lambda d: -(docs[d]["views"] or 0)):
            self.by_artist.setdefault((docs[doc_id]["artist"] or "").lower(), []).append(doc_id)

    @classmethod
    def from_files(cls, index_path, corpus_path):
        index = load_index(index_path)
        if "vocab" not in index:
            raise ValueError("index.pkl is from an older version: run python -m scripts.build_index")
        with open(corpus_path, encoding="utf-8") as f:
            lyrics = {song["id"]: song["lyrics"] for song in map(json.loads, f)}
        if lyrics.keys() != index["docs"].keys():
            raise ValueError("index and corpus hold different songs: run python -m scripts.build_index")
        return cls(index, lyrics)

    def search(self, query, method="bm25", page=1, genre=None, year_from=None, year_to=None):
        start = time.perf_counter()
        ranked = self.rankers[method](query)
        corrected = self.spell.correct(query)
        if corrected:  # a word looks like a typo: use the fixed query when it finds something
            fixed = self.rankers[method](corrected)
            if fixed:
                ranked = fixed
            else:
                corrected = None
        query_used = corrected or query
        docs = self.index["docs"]
        if genre or year_from or year_to:
            ranked = [(d, s) for d, s in ranked
                      if (not genre or docs[d]["tag"] == genre)
                      and (not year_from or (docs[d]["year"] or 0) >= year_from)
                      and (not year_to or (docs[d]["year"] or 0) <= year_to)]
        first = (page - 1) * PAGE_SIZE
        results = []
        for rank, (doc_id, score) in enumerate(ranked[first:first + PAGE_SIZE], first + 1):
            results.append({**self.card(doc_id), "rank": rank, "score": round(score, 4),
                            "snippet": snippet(self.lyrics[doc_id], query_used)})
        return {
            "query": query, "corrected_query": corrected, "method": method, "total": len(ranked), "page": page,
            "pages": ceil(len(ranked) / PAGE_SIZE),
            "took_ms": round((time.perf_counter() - start) * 1000, 1), "results": results,
        }

    def song(self, doc_id, query=""):
        """The song's fields plus lyrics_html, or None for an unknown id."""
        doc = self.index["docs"].get(doc_id)
        if doc is None:
            return None
        more = [d for d in self.by_artist[(doc["artist"] or "").lower()] if d != doc_id][:5]
        return {"id": doc_id, **doc, "lyrics_html": highlight(self.lyrics[doc_id], query),
                "genius_url": f"https://genius.com/songs/{doc_id}",
                "more_by_artist": [self.card(d) for d in more],
                "similar": [self.card(d) for d in self.similar(doc_id)]}

    def similar(self, doc_id, k=5, n_terms=10):
        """Songs by other artists that share this song's most distinctive lyric words (TF-IDF weight)."""
        postings = self.index["fields"]["lyrics"]["postings"]
        n = self.index["N"]
        tf = Counter(tokenize(self.lyrics[doc_id]))
        weight = {t: (1 + log(f)) * log(n / len(postings[t])) for t, f in tf.items() if len(postings.get(t, ())) > 1}
        top = sorted(weight, key=weight.get, reverse=True)[:n_terms]
        if not top:
            return []
        ranked = bm25_search(self.index, None, lambda _: top, weights={"lyrics": 1.0, "title": 0.0, "artist": 0.0})
        artist = self.index["docs"][doc_id]["artist"]
        return [d for d, _ in ranked if self.index["docs"][d]["artist"] != artist][:k]

    def genres(self):
        return sorted({doc["tag"] for doc in self.index["docs"].values() if doc["tag"]})

    def card(self, doc_id):
        doc = self.index["docs"][doc_id]
        return {"id": doc_id, **{k: doc[k] for k in CARD}}
