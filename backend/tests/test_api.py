import json

import pytest
from fastapi.testclient import TestClient

from app import main
from app.engine import SearchEngine
from app.index import build_index, save_index
from app.tokenizer import tokenize

# Made-up songs: 12 about rain (to get two pages) and one with characters that need escaping.
SONGS = [{"id": i, "title": f"Song {i}", "artist": "Grey Sky", "year": 2000, "tag": "pop", "views": i,
          "lyrics": "rain " * i + "falling"} for i in range(1, 13)]
SONGS.append({"id": 99, "title": "Markup", "artist": "Neon Road", "year": 2015, "tag": "rock", "views": 1,
              "lyrics": "<script>alert(1)</script> sunshine & shadows"})


@pytest.fixture
def client():
    engine = SearchEngine(build_index(SONGS, tokenize), {s["id"]: s["lyrics"] for s in SONGS})
    main.app.dependency_overrides[main.get_engine] = lambda: engine
    yield TestClient(main.app)
    main.app.dependency_overrides.clear()


def test_search_matches_contract(client):
    body = client.get("/api/search", params={"q": "rain", "method": "boolean", "page": 2}).json()
    assert set(body) == {"query", "corrected_query", "method", "total", "page", "pages", "took_ms", "results"}
    assert (body["query"], body["method"], body["total"], body["page"], body["pages"]) == ("rain", "boolean", 12, 2, 2)
    assert [r["rank"] for r in body["results"]] == [11, 12]
    assert [r["id"] for r in body["results"]] == [2, 1]  # Boolean orders by views
    assert set(body["results"][0]) == {"id", "title", "artist", "year", "tag", "views", "rank", "score", "snippet"}


def test_bm25_is_the_default(client):
    body = client.get("/api/search", params={"q": "rain"}).json()
    assert body["method"] == "bm25"
    assert body["total"] == 12
    assert body["results"][0]["id"] == 12  # most rain


def test_no_match(client):
    body = client.get("/api/search", params={"q": "zebra"}).json()
    assert (body["total"], body["pages"], body["results"]) == (0, 0, [])


@pytest.mark.parametrize("params", [{}, {"q": "rain", "method": "x"}, {"q": "rain", "page": 0},
                                    {"q": "a" * 501}, {"q": "rain", "year_from": "x"},
                                    {"q": "rain", "year_to": 1800}, {"q": "rain", "genre": "g" * 41}])
def test_bad_requests(client, params):
    assert client.get("/api/search", params=params).status_code == 422


def test_song_and_escaping(client):
    body = client.get("/api/song/99", params={"q": "sunshine"}).json()
    assert set(body) == {"id", "title", "artist", "year", "tag", "views", "lyrics_html",
                         "genius_url", "more_by_artist", "similar"}
    assert body["genius_url"] == "https://genius.com/songs/99"
    assert body["lyrics_html"] == "&lt;script&gt;alert(1)&lt;/script&gt; <mark>sunshine</mark> &amp; shadows"
    snippet = client.get("/api/search", params={"q": "sunshine"}).json()["results"][0]["snippet"]
    assert snippet == body["lyrics_html"]  # shorter than a snippet, so shown whole


def test_unknown_song(client):
    assert client.get("/api/song/12345").status_code == 404


def test_from_files(tmp_path):
    corpus, path = tmp_path / "corpus.jsonl", tmp_path / "index.pkl"
    corpus.write_text("".join(json.dumps(s) + "\n" for s in SONGS), encoding="utf-8")
    save_index(build_index(SONGS, tokenize), path)
    assert SearchEngine.from_files(path, corpus).search("sunshine")["total"] == 1
    save_index(build_index(SONGS[:2], tokenize), path)
    with pytest.raises(ValueError):
        SearchEngine.from_files(path, corpus)
    old = build_index(SONGS, tokenize)
    del old["vocab"]  # an index built before spelling correction
    save_index(old, path)
    with pytest.raises(ValueError, match="build_index"):
        SearchEngine.from_files(path, corpus)


def test_missing_data_gives_503(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DATA", tmp_path)
    main.load_engine.cache_clear()
    response = TestClient(main.app).get("/api/search", params={"q": "rain"})
    main.load_engine.cache_clear()
    assert response.status_code == 503


def test_info(client):
    assert client.get("/api/info").json() == {"songs": 13, "genres": ["pop", "rock"]}


def test_genre_and_year_filters(client):
    assert client.get("/api/search", params={"q": "sunshine rain", "genre": "rock"}).json()["total"] == 1
    assert client.get("/api/search", params={"q": "sunshine rain", "genre": "pop"}).json()["total"] == 12
    assert client.get("/api/search", params={"q": "sunshine", "year_from": 2016}).json()["total"] == 0
    assert client.get("/api/search", params={"q": "sunshine", "year_from": 2010, "year_to": 2015}).json()["total"] == 1


def test_spelling_correction(client):
    body = client.get("/api/search", params={"q": "sunshyne"}).json()
    assert body["corrected_query"] is None  # in one song only, so not offered as a fix
    body = client.get("/api/search", params={"q": "fallinf"}).json()
    assert (body["corrected_query"], body["total"]) == ("falling", 12)
    assert "<mark>falling</mark>" in body["results"][0]["snippet"]
    assert client.get("/api/search", params={"q": "rain"}).json()["corrected_query"] is None


def test_more_by_artist_and_similar():
    songs = [{"id": 1, "title": "Ocean", "artist": "Blue", "year": 2000, "tag": "pop", "views": 5,
              "lyrics": "ocean waves crash against the lighthouse"},
             {"id": 2, "title": "Shore", "artist": "Blue", "year": 2001, "tag": "pop", "views": 9,
              "lyrics": "ocean waves and lighthouse light"},
             {"id": 3, "title": "Harbor", "artist": "Red", "year": 2002, "tag": "rock", "views": 1,
              "lyrics": "lighthouse waves over the harbor"},
             {"id": 4, "title": "Desert", "artist": "Red", "year": 2003, "tag": "rock", "views": 2,
              "lyrics": "sand and sun and dry wind"}]
    engine = SearchEngine(build_index(songs, tokenize), {s["id"]: s["lyrics"] for s in songs})
    song = engine.song(1)
    assert [s["id"] for s in song["more_by_artist"]] == [2]
    assert [s["id"] for s in song["similar"]] == [3]  # shares words; song 2 is by the same artist
    assert set(song["similar"][0]) == {"id", "title", "artist", "year", "tag", "views"}
