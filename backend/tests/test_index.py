import json

from app.index import build_index, load_index, save_index
from app.tokenizer import tokenize
from scripts.build_index import main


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


def test_save_and_load(tiny_index, tmp_path):
    path = tmp_path / "new_folder" / "index.pkl"
    save_index(tiny_index, path)
    assert load_index(path) == tiny_index
    assert [p.name for p in path.parent.iterdir()] == ["index.pkl"]  # no temporary file left


def test_build_script(tmp_path):
    songs = [{"id": 5, "title": "Running", "artist": "Beyoncé", "year": 2001, "tag": "pop", "views": 10,
              "lyrics": "I'm running in the nights"}]
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in songs), encoding="utf-8")
    main(corpus, tmp_path / "index.pkl")
    assert load_index(tmp_path / "index.pkl") == build_index(songs, tokenize)
