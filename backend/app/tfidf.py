"""RK-02: TF-IDF ranking over the index (contract 1.3).

A song is one bag of terms: lyrics, title and artist together (field weighting is BM25's job, RK-03).
    weight(t, d) = (1 + ln tf) * ln(N / df)     tf summed over the fields, df = songs with t in any field
The query gets the same weighting; score = cosine(query, song), so scores are in [0, 1].
Songs with score 0 are left out; order is score high to low, ties by id so the order is stable.
"""
from collections import Counter
from math import log, sqrt

from app.index import FIELDS


def term_postings(index, term):
    """{doc id: tf} for `term`, summed over all fields."""
    merged = Counter()
    for field in FIELDS:
        merged.update(index["fields"][field]["postings"].get(term, {}))
    return merged


def tfidf_norms(index):
    """{doc id: length of the song's TF-IDF vector}. One pass over all postings: compute once, pass to every search."""
    terms = set().union(*(index["fields"][f]["postings"] for f in FIELDS))
    squares = Counter()
    for term in terms:
        postings = term_postings(index, term)
        idf = log(index["N"] / len(postings))
        for doc_id, tf in postings.items():
            squares[doc_id] += ((1 + log(tf)) * idf) ** 2
    return {doc_id: sqrt(s) for doc_id, s in squares.items()}


def tfidf_search(index, query, tokenize, norms=None):
    """Return [(doc_id, score), ...]. Pass `norms` from tfidf_norms(index) to skip recomputing them per query."""
    if norms is None:
        norms = tfidf_norms(index)
    dots, q_squares = Counter(), 0.0
    for term, q_tf in Counter(tokenize(query)).items():
        postings = term_postings(index, term)
        if not postings:
            continue
        idf = log(index["N"] / len(postings))
        q_weight = (1 + log(q_tf)) * idf
        q_squares += q_weight ** 2
        for doc_id, tf in postings.items():
            dots[doc_id] += q_weight * (1 + log(tf)) * idf
    if not q_squares:
        return []
    q_norm = sqrt(q_squares)
    scores = [(d, dot / (q_norm * norms[d])) for d, dot in dots.items() if dot > 0]
    return sorted(scores, key=lambda s: (-s[1], s[0]))
