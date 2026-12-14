"""write N English songs (1960-2024) of the Genius CSV as sample.jsonl (contract 1.1),
an equal share per genre (the CSV is sorted by id, and the first rows are almost all rap).

Run from backend/:  python -m scripts.make_sample [csv] [out] [n]
"""
import csv
import json
import sys
from pathlib import Path

from scripts.clean import clean_lyrics, clean_text, is_translation, too_short

ROOT = Path(__file__).resolve().parents[2]
TAGS = ("pop", "rap", "rock", "rb", "country")  # "misc" is skipped: on Genius it is mostly poems and transcripts


def to_record(row):
    """Genius CSV row -> cleaned corpus record, or None unless it is an English song from 1960-2024
    with at least MIN_WORDS words of lyrics. Translation pages are dropped too."""
    try:
        song_id, year, views = int(row["id"]), int(row["year"]), int(row["views"])
    except ValueError:
        return None
    if row["language"] != "en" or not 1960 <= year <= 2024 or is_translation(row["artist"]):
        return None
    lyrics = clean_lyrics(row["lyrics"])
    if too_short(lyrics) or not clean_text(row["title"]):  # 2 songs have no title left: nothing to show on the card
        return None
    return {"id": song_id, "title": clean_text(row["title"]), "artist": clean_text(row["artist"]).split(" Lyrics - ", 1)[-1],  # "My Shot Lyrics - Lin-Manuel Miranda"
            "year": year, "tag": row["tag"], "views": views, "lyrics": lyrics}


def main(src=ROOT / "data/raw/song_lyrics.csv", out=ROOT / "data/processed/sample.jsonl", n=500):
    csv.field_size_limit(2**31 - 1)  # some lyrics are longer than csv's 128 KB default
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    quota = int(n) // len(TAGS)
    counts = dict.fromkeys(TAGS, 0)
    with open(src, encoding="utf-8", newline="") as f, open(out, "w", encoding="utf-8") as w:
        for row in csv.DictReader(f):
            if counts.get(row["tag"], quota) >= quota:
                continue
            record = to_record(row)
            if record:
                w.write(json.dumps(record, ensure_ascii=False) + "\n")
                counts[row["tag"]] += 1
                if sum(counts.values()) == quota * len(TAGS):
                    break
    print(f"wrote {sum(counts.values())} songs to {out}: {counts}")


if __name__ == "__main__":
    main(*sys.argv[1:])
