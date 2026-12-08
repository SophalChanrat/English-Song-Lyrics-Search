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
- Lyrics are not in the index; the API reads them from corpus.jsonl for the song page.
"""
from collections import Counter

FIELDS = ("lyrics", "title", "artist")
META = ("title", "artist", "year", "tag", "views")


def build_index(songs, tokenize):
    """songs: corpus records (contract 1.1). tokenize: str -> list of terms."""
    index = {"N": 0, "docs": {}, "fields": {f: {"postings": {}, "doc_len": {}} for f in FIELDS}}
    for song in songs:
        doc_id = song["id"]
        index["docs"][doc_id] = {k: song.get(k) for k in META}
        for field in FIELDS:
            tokens = tokenize(song.get(field) or "")
            index["fields"][field]["doc_len"][doc_id] = len(tokens)
            postings = index["fields"][field]["postings"]
            for term, tf in Counter(tokens).items():
                postings.setdefault(term, {})[doc_id] = tf
    index["N"] = len(index["docs"])
    return index
