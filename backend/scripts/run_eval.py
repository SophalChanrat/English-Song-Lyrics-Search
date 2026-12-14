"""EV-03: compare the search methods on the test queries (EV-02) with the Lesson 4 metrics (EV-01).

Run from backend/:  python -m scripts.run_eval [corpus] [queries] [out]
Prints the results and writes them to backend/eval/results.md.
"""
import json
import sys
import time
from pathlib import Path

from app.bm25 import B, FIELD_WEIGHTS, K1, bm25_search
from app.boolean import boolean_search
from app.index import build_index
from app.metrics import mrr, ndcg_at_k, success_at_k
from app.tfidf import tfidf_norms, tfidf_search
from app.tokenizer import tokenize
from scripts.make_sample import ROOT

TYPES = ("exact", "changed", "missing")


def evaluate(search, queries, k=10):
    """search: query text -> [(doc_id, score), ...].
    Returns MAP (= MRR), Recall@k and NDCG@k over all queries, and MRR per query type."""
    runs = {t: [] for t in TYPES}
    for q in queries:
        ranked_ids = [doc_id for doc_id, _ in search(q["query"])]
        runs[q["type"]].append((ranked_ids, q["song_id"]))
    everything = [run for t in TYPES for run in runs[t]]
    result = {"mrr": mrr(everything), "recall": success_at_k(everything, k), "ndcg": ndcg_at_k(everything, k)}
    for t in TYPES:
        result[f"mrr_{t}"] = mrr(runs[t])
    return result


def methods(index, tok):
    """The search methods to compare, the same ones the website offers."""
    norms = tfidf_norms(index)
    return {
        "Boolean": lambda q: boolean_search(index, q, tok),
        "TF-IDF": lambda q: tfidf_search(index, q, tok, norms),
        "BM25": lambda q: bm25_search(index, q, tok),
    }


def to_markdown(results, n_songs, n_queries, k=10):
    lines = [
        "# EV-03: search method comparison",
        "",
        f"{n_queries} test queries (`backend/eval/queries.json`, 10 exact, 10 with one word changed, "
        f"10 with one word missing) on {n_songs:,} songs. Each query has exactly one relevant song.",
        "Same tokenizer as the website (`app/tokenizer.py`: stop words removed, Porter stemming). "
        f"BM25: k1 = {K1}, b = {B}, field weights {FIELD_WEIGHTS}.",
        "",
        f"| Method | MAP (= MRR) | Recall@{k} | NDCG@{k} | MRR exact | MRR changed | MRR missing |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, r in results.items():
        lines.append(f"| {name} | {r['mrr']:.3f} | {r['recall']:.3f} | {r['ndcg']:.3f} | {r['mrr_exact']:.3f} "
                     f"| {r['mrr_changed']:.3f} | {r['mrr_missing']:.3f} |")
    lines += [
        "",
        "With one relevant song at rank r: Average Precision = 1/r, so MAP equals MRR; Recall@k is 1 if r <= k;",
        f"NDCG@k = 1/log2(r + 1) (binary relevance, IDCG = 1). Precision@{k} is Recall@{k} / {k}, so it is left out.",
    ]
    return "\n".join(lines) + "\n"


def main(corpus=ROOT / "data/processed/corpus.jsonl", queries=ROOT / "backend/eval/queries.json",
         out=ROOT / "backend/eval/results.md"):
    with open(corpus, encoding="utf-8") as f:
        songs = [json.loads(line) for line in f]
    with open(queries, encoding="utf-8") as f:
        qs = json.load(f)
    ids = {song["id"] for song in songs}
    missing = [q["song_id"] for q in qs if q["song_id"] not in ids]
    if missing:
        raise SystemExit(f"these test songs are not in the corpus, update queries.json: {missing}")

    start = time.perf_counter()
    index = build_index(songs, tokenize)
    print(f"built index of {index['N']:,} songs in {time.perf_counter() - start:.1f} s")

    results = {}
    for name, search in methods(index, tokenize).items():
        results[name] = evaluate(search, qs)
        r = results[name]
        print(f"{name:8}  MAP {r['mrr']:.3f}  Recall@10 {r['recall']:.3f}  NDCG@10 {r['ndcg']:.3f}")

    report = to_markdown(results, index["N"], len(qs))
    Path(out).write_text(report, encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
