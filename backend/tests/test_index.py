from app.index import build_index


def test_tiny_index(tiny_index):
    lyrics = tiny_index["fields"]["lyrics"]
    assert tiny_index["N"] == 3
    assert lyrics["postings"]["love"] == {1: 2, 2: 1}
    assert lyrics["postings"]["night"] == {1: 1, 3: 1}
    assert lyrics["doc_len"] == {1: 4, 2: 4, 3: 6}
    assert tiny_index["fields"]["title"]["postings"]["rain"] == {2: 1}
    assert tiny_index["fields"]["artist"]["doc_len"][3] == 2
    assert tiny_index["docs"][3] == {"title": "City Lights", "artist": "Neon Road", "year": 2015,
                                     "tag": "pop", "views": 1200}


def test_empty_field_still_has_doc_len():
    index = build_index([{"id": 7, "title": "x", "artist": "", "lyrics": None}], str.split)
    assert index["fields"]["artist"]["doc_len"] == {7: 0}
    assert index["fields"]["lyrics"]["postings"] == {}
