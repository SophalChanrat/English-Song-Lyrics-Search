"""EV-03: compare the search methods on the test queries (EV-02) with MRR and Success@10 (EV-01).

Run from backend/:  python -m scripts.run_eval [corpus] [queries] [out]
Prints the results and writes them to backend/eval/results.md.
"""
import json
import re
import sys
import time
from pathlib import Path

from app.boolean import boolean_search
from app.index import build_index
from app.metrics import mrr, success_at_k
from app.bm25 import bm25_search
from app.tfidf import tfidf_norms, tfidf_search
from scripts.make_sample import ROOT

TYPES = ("exact", "changed", "missing")


def tokenize(text):
    """Stand-in until Kuy's tokenizer (TX-01) is merged: lowercase words, no stop words, no stemming."""
    return re.findall(r"[a-z0-9']+", text.lower())


def evaluate(search, queries, k=10):
    """search: query text -> [(doc_id, score), ...]. Returns MRR and Success@k, overall and per query type."""
    runs = {t: [] for t in TYPES}
    for q in queries:
        ranked_ids = [doc_id for doc_id, _ in search(q["query"])]
        runs[q["type"]].append((ranked_ids, q["song_id"]))
    everything = [run for t in TYPES for run in runs[t]]
    result = {"mrr": mrr(everything), "success": success_at_k(everything, k)}
    for t in TYPES:
        result[f"mrr_{t}"] = mrr(runs[t])
    return result


def methods(index, tok):
    """The search methods to compare."""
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
        f"{n_queries} test queries (`backend/eval/queries.json`) on {n_songs:,} songs.",
        "",
        f"| Method | MRR | Success@{k} | MRR exact | MRR changed | MRR missing |",
        "|---|---|---|---|---|---|",
    ]
    for name, r in results.items():
        lines.append(f"| {name} | {r['mrr']:.3f} | {r['success']:.3f} | {r['mrr_exact']:.3f} "
                     f"| {r['mrr_changed']:.3f} | {r['mrr_missing']:.3f} |")
    return "\n".join(lines) + "\n"


def main(corpus=ROOT / "data/processed/corpus.jsonl", queries=ROOT / "backend/eval/queries.json",
         out=ROOT / "backend/eval/results.md"):
    with open(corpus, encoding="utf-8") as f:
        songs = [json.loads(line) for line in f]
    with open(queries, encoding="utf-8") as f:
        qs = json.load(f)

    start = time.perf_counter()
    index = build_index(songs, tokenize)
    print(f"built index of {index['N']:,} songs in {time.perf_counter() - start:.1f} s")

    results = {}
    for name, search in methods(index, tokenize).items():
        results[name] = evaluate(search, qs)
        r = results[name]
        print(f"{name:8}  MRR {r['mrr']:.3f}  Success@10 {r['success']:.3f}")

    report = to_markdown(results, index["N"], len(qs))
    Path(out).write_text(report, encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
