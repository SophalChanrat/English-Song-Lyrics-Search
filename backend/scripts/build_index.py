"""IX-01: corpus.jsonl -> index.pkl (contract 1.3), with the TX-01 tokenizer.

Run from backend/:  python -m scripts.build_index [corpus] [out]
On the sample:      python -m scripts.build_index ../data/processed/sample.jsonl ../data/processed/sample_index.pkl
"""
import json
import sys
import time
from pathlib import Path

from app.index import build_index, save_index
from app.tokenizer import tokenize
from scripts.make_sample import ROOT


def main(corpus=ROOT / "data/processed/corpus.jsonl", out=ROOT / "data/processed/index.pkl"):
    start = time.perf_counter()
    with open(corpus, encoding="utf-8") as f:
        index = build_index((json.loads(line) for line in f), tokenize)  # one song in memory at a time
    save_index(index, out)
    size = Path(out).stat().st_size / 1e6
    terms = len(index["fields"]["lyrics"]["postings"])
    print(f"indexed {index['N']:,} songs ({terms:,} lyric terms) in {time.perf_counter() - start:.1f} s; "
          f"wrote {out} ({size:.1f} MB)")


if __name__ == "__main__":
    main(*sys.argv[1:])
