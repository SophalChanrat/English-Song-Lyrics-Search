"""EV-01: evaluation metrics. Each test query has exactly one correct song.

With one relevant song per query, the Lesson 4 metrics reduce to simple formulas
(r = rank of the correct song):
  Average Precision = 1 / r, so MAP = MRR
  Recall@k          = 1 if r <= k else 0, so mean Recall@k = success_at_k
  NDCG@k            = 1 / log2(r + 1) if r <= k else 0 (binary gain 2^1 - 1 = 1, IDCG@k = 1)
"""
from math import log2


def reciprocal_rank(ranked_ids, correct_id):
    """1 / position of the correct song (positions start at 1); 0 if it is not in the list."""
    for position, doc_id in enumerate(ranked_ids, start=1):
        if doc_id == correct_id:
            return 1 / position
    return 0.0


def mrr(runs):
    """Mean Reciprocal Rank (= MAP here). runs: list of (ranked_ids, correct_id), one per query."""
    if not runs:
        return 0.0
    return sum(reciprocal_rank(ids, correct) for ids, correct in runs) / len(runs)


def success_at_k(runs, k=10):
    """Share of queries whose correct song is in the top k results (= mean Recall@k here)."""
    if not runs:
        return 0.0
    hits = sum(1 for ids, correct in runs if correct in ids[:k])
    return hits / len(runs)


def ndcg_at_k(runs, k=10):
    """Mean NDCG@k with one relevant song: DCG = 1 / log2(rank + 1) if it is in the top k, IDCG = 1."""
    if not runs:
        return 0.0
    total = 0.0
    for ids, correct in runs:
        top = list(ids[:k])
        if correct in top:
            total += 1 / log2(top.index(correct) + 2)  # rank = index + 1, so log2(rank + 1)
    return total / len(runs)
