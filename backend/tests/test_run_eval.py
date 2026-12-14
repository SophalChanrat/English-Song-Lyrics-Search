import pytest

from scripts.run_eval import evaluate, to_markdown


def fake_search(query):
    # always returns songs 3, 1, 2 in that order, whatever the query
    return [(3, 1.0), (1, 0.5), (2, 0.2)]


QUERIES = [
    {"query": "a", "song_id": 3, "type": "exact"},     # rank 1 -> 1
    {"query": "b", "song_id": 1, "type": "changed"},   # rank 2 -> 0.5
    {"query": "c", "song_id": 9, "type": "missing"},   # not found -> 0
]


def test_evaluate_worked_example():
    r = evaluate(fake_search, QUERIES, k=1)
    assert r["mrr"] == pytest.approx((1 + 0.5 + 0) / 3)
    assert r["recall"] == pytest.approx(1 / 3)           # only the first query has its song at rank 1
    assert r["ndcg"] == pytest.approx(1 / 3)             # rank 1 -> 1/log2(2) = 1; the rest is outside the top 1
    assert r["mrr_exact"] == 1.0
    assert r["mrr_changed"] == 0.5
    assert r["mrr_missing"] == 0.0


def test_evaluate_with_real_boolean(tiny_index):
    from app.boolean import boolean_search
    queries = [{"query": "love night", "song_id": 1, "type": "exact"},
               {"query": "rain", "song_id": 2, "type": "missing"},
               {"query": "love umbrella", "song_id": 1, "type": "changed"}]   # AND fails: no "umbrella"
    r = evaluate(lambda q: boolean_search(tiny_index, q, str.split), queries)
    assert r["mrr_exact"] == 1.0
    assert r["mrr_missing"] == 1.0
    assert r["mrr_changed"] == 0.0


def test_to_markdown():
    r = {"mrr": 0.5, "recall": 0.75, "ndcg": 0.6, "mrr_exact": 1.0, "mrr_changed": 0.25, "mrr_missing": 0.25}
    md = to_markdown({"Boolean": r}, 20000, 30)
    assert "| Boolean | 0.500 | 0.750 | 0.600 | 1.000 | 0.250 | 0.250 |" in md
    assert "20,000 songs" in md
