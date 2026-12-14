"""Inverted index, contract 1.3. The rankers (Boolean, TF-IDF, BM25) read only this structure.

index = {
    "N": 3,                                         # number of songs
    "docs": {
        123: {"title": "...", "artist": "...", "year": 2015, "tag": "pop", "views": 1500000},
    },
    "fields": {
        "lyrics": {
            "postings": {"love": {123: 4, 456: 1}},  # term -> {doc id: term frequency}
            "doc_len":  {123: 210, 456: 95},         # doc id -> number of tokens in this field
        },
        "title":  {same shape},
        "artist": {same shape},
    },
}

- Doc ids are ints (the corpus "id"). Every song is in every field's doc_len, with 0 if the field is empty.
- Terms are whatever the tokenizer (TX-01) returns: lowercased, stop words removed, stemmed.
- Not stored because it is one line to derive:
  document frequency = len(postings[term]); average length = sum(doc_len.values()) / N.
- "vocab": raw word (not stemmed, stop words kept) -> number of songs with it, for spelling correction.
- Lyrics are not in the index; the API reads them from corpus.jsonl for the song page.

Build the file once with `python -m scripts.build_index`, then read it with load_index().
"""
import pickle
from collections import Counter
from pathlib import Path

from app.spell import words

FIELDS = ("lyrics", "title", "artist")
META = ("title", "artist", "year", "tag", "views")


def build_index(songs, tokenize):
    """songs: corpus records (contract 1.1). tokenize: str -> list of terms."""
    index = {"N": 0, "docs": {}, "fields": {f: {"postings": {}, "doc_len": {}} for f in FIELDS}}
    vocab = Counter()
    for song in songs:
        vocab.update(set(words(" ".join(song.get(f) or "" for f in FIELDS))))
        doc_id = song["id"]
        index["docs"][doc_id] = {k: song.get(k) for k in META}
        for field in FIELDS:
            tokens = tokenize(song.get(field) or "")
            index["fields"][field]["doc_len"][doc_id] = len(tokens)
            postings = index["fields"][field]["postings"]
            for term, tf in Counter(tokens).items():
                postings.setdefault(term, {})[doc_id] = tf
    index["N"] = len(index["docs"])
    index["vocab"] = dict(vocab)
    return index


def save_index(index, path):
    """Write the index to `path` (pickle: keeps the int doc ids and loads fast)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "wb") as f:
        pickle.dump(index, f, protocol=pickle.HIGHEST_PROTOCOL)
    tmp.replace(path)  # an interrupted build never leaves half an index behind


def load_index(path):
    """Read an index written by save_index. Unpickling can run code: only load files you built yourself."""
    with open(path, "rb") as f:
        return pickle.load(f)
