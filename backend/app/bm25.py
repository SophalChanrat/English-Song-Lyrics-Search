"""RK-03: BM25 ranking over the index (contract 1.3), with title and artist weighted higher.

Same formula as Lab 3/4, for one query term t in song d:
    idf_bm25(t) * f * (k1 + 1) / (f + k1 * (1 - b + b * dl / AVGDL))
    idf_bm25(t) = ln((N - df + 0.5) / (df + 0.5) + 1)     df = songs with t in any field; never negative
A song has three fields, so f is the weighted sum of each field's tf, each length-normalized on its own
(BM25F): f = sum of  weight * tf / (1 - b + b * dl / AVGDL)  per field, then the formula above with dl = AVGDL.
Songs with score 0 are left out; order is score high to low, ties by id so the order is stable.
"""
from math import log

from app.index import FIELDS

K1 = 1.5
B = 0.75
FIELD_WEIGHTS = {"lyrics": 1.0, "title": 2.0, "artist": 2.0}


def idf_bm25(n, df):
    return log((n - df + 0.5) / (df + 0.5) + 1)


def avg_lengths(index):
    """{field: AVGDL}."""
    return {f: sum(index["fields"][f]["doc_len"].values()) / max(index["N"], 1) for f in FIELDS}


def weighted_tf(index, term, avgdl, b, weights):
    """{doc id: f} for `term`: each field's tf length-normalized and weighted, then summed."""
    f = {}
    for field in FIELDS:
        if not avgdl[field]:  # field empty in every song: nothing to match
            continue
        postings = index["fields"][field]["postings"].get(term, {})
        doc_len = index["fields"][field]["doc_len"]
        for doc_id, tf in postings.items():
            f[doc_id] = f.get(doc_id, 0.0) + weights[field] * tf / (1 - b + b * doc_len[doc_id] / avgdl[field])
    return f


def bm25_search(index, query, tokenize, k1=K1, b=B, weights=FIELD_WEIGHTS):
    """Return [(doc_id, score), ...]."""
    avgdl = avg_lengths(index)
    scores = {}
    for term in set(tokenize(query)):  # each unique query term once, as in the lab
        f = weighted_tf(index, term, avgdl, b, weights)
        idf = idf_bm25(index["N"], len(f))
        for doc_id, fd in f.items():
            scores[doc_id] = scores.get(doc_id, 0.0) + idf * (fd * (k1 + 1)) / (fd + k1)
    scored = [s for s in scores.items() if s[1] > 0]
    return sorted(scored, key=lambda x: (-x[1], x[0]))
