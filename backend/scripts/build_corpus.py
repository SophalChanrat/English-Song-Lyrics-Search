"""DA-02: the N most viewed English songs (1960-2024) of the Genius CSV -> corpus.jsonl (contract 1.1).

Reads the CSV one row at a time, so memory stays small. Run from backend/:
    python -m scripts.build_corpus [csv] [out] [n]
Sithav's cleaning (DA-03) plugs in where marked once it is merged.
"""
import csv
import heapq
import json
import sys
from pathlib import Path

from scripts.make_sample import ROOT, TAGS, to_record


def top_songs(rows, n):
    """Most viewed n songs among the rows that pass to_record, most viewed first."""
    heap = []  # min-heap of (views, id, record): the smallest of the kept songs is popped first
    for row in rows:
        if row["tag"] not in TAGS:
            continue
        record = to_record(row)
        if record:
            # DA-03: clean record["lyrics"] here and skip the song if the cleaner drops it.
            item = (record["views"], record["id"], record)
            if len(heap) < n:
                heapq.heappush(heap, item)
            elif item > heap[0]:
                heapq.heapreplace(heap, item)
    return [record for _, _, record in sorted(heap, reverse=True)]


def main(src=ROOT / "data/raw/song_lyrics.csv", out=ROOT / "data/processed/corpus.jsonl", n=20000):
    csv.field_size_limit(2**31 - 1)  # some lyrics are longer than csv's 128 KB default
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(src, encoding="utf-8", newline="") as f:
        songs = top_songs(csv.DictReader(f), int(n))
    with open(out, "w", encoding="utf-8") as w:
        for record in songs:
            w.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"wrote {len(songs)} songs to {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
