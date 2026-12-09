"""EV-02: make test queries from the corpus. Each query has exactly one correct song.

Each query is a line from a song, in one of three versions:
  exact    the line as it is                    "i will always love you"
  changed  one word swapped for another word    "i will always need you"
  missing  one word left out                    "i will love you"

Run from backend/:  python -m scripts.make_queries [corpus] [out] [n]
Then CHECK THE OUTPUT BY HAND and fix any query that looks unnatural.
"""
import json
import random
import re
import sys
from pathlib import Path

from scripts.make_sample import ROOT, TAGS

TYPES = ("exact", "changed", "missing")
# Common lyric words used as the "misheard" replacement in a changed query.
SWAPS = ("baby", "heart", "night", "time", "girl", "world", "dream", "fire", "home", "light")
MIN_WORDS, MAX_WORDS = 6, 10


def words(line):
    """'I'm on my way, baby!' -> ["i'm", 'on', 'my', 'way', 'baby']"""
    return re.findall(r"[a-z0-9']+", line.lower())


def pick_line(lyrics, rng):
    """A random line with MIN_WORDS..MAX_WORDS words that appears only once in the song, or None."""
    lines = [words(line) for line in lyrics.split("\n")]
    candidates = [w for w in lines if MIN_WORDS <= len(w) <= MAX_WORDS and lines.count(w) == 1]
    return rng.choice(candidates) if candidates else None


def change_one_word(line, rng):
    """Swap one word (not the first) for a common lyric word that is not already in the line."""
    out = list(line)
    i = rng.randrange(1, len(out))
    out[i] = rng.choice([w for w in SWAPS if w not in line])
    return out


def drop_one_word(line, rng):
    """Leave out one word (not the first)."""
    out = list(line)
    del out[rng.randrange(1, len(out))]
    return out


def make_queries(songs, n=30, seed=42):
    """songs: corpus records, most viewed first. Picks n songs spread evenly over the genres,
    and makes n // 3 queries of each type."""
    rng = random.Random(seed)
    per_tag = -(-n // len(TAGS))                 # n / number of genres, rounded up
    taken = dict.fromkeys(TAGS, 0)
    queries = []
    for song in songs:
        if len(queries) == n:
            break
        if taken.get(song["tag"], per_tag) >= per_tag:
            continue
        line = pick_line(song["lyrics"], rng)
        if line is None:
            continue
        kind = TYPES[len(queries) % 3]
        if kind == "changed":
            line = change_one_word(line, rng)
        elif kind == "missing":
            line = drop_one_word(line, rng)
        queries.append({"query": " ".join(line), "song_id": song["id"], "type": kind,
                        "title": song["title"], "artist": song["artist"]})
        taken[song["tag"]] += 1
    return queries


def main(src=ROOT / "data/processed/corpus.jsonl", out=ROOT / "backend/eval/queries.json", n=30):
    with open(src, encoding="utf-8") as f:
        songs = [json.loads(line) for line in f]
    songs.sort(key=lambda s: -s["views"])
    queries = make_queries(songs, int(n))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as w:
        json.dump(queries, w, indent=2, ensure_ascii=False)
    print(f"wrote {len(queries)} queries to {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
