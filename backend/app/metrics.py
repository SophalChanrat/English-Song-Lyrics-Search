"""EV-01: evluation metrics. Each test query has exacly one correct song"""


def reciprocal_rank(ranked_ids, correct_id):
    """1/ position of the correct song (position start at 1); 0 if it is nit in the list."""
    for position, doc_id in enumerate(ranked_ids, start=1):
        if doc_id == correct_id:
            return 1 / position
    return 0.0


def mrr(runs):
    """Mean Reciprocal Rank. runs: list of (ranked_ids, correct_id), one per query."""
    if not runs:
        return 0.0
    return sum(reciprocal_rank(ids, correct) for ids, correct in runs) / len(runs)


def success_at_k(runs, k=10):
    """Share of queries whose correct song is in the top k results."""
    if not runs:
        return 0.0
    hits = sum(1 for ids, correct in runs if correct in ids[:k])
    return hits / len(runs)