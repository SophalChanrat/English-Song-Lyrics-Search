import random
from collections import Counter

from scripts.make_queries import change_one_word, drop_one_word, make_queries, pick_line, words

LINE = ["you", "are", "the", "light", "of", "my", "life"]


def fake_song(song_id, tag):
    # made-up lyrics: a short line, a repeated line (chorus) and one usable line
    lyrics = (f"hey hey\n"
            f"we sing it loud we sing it proud\n"
            f"we sing it loud we sing it proud\n"
            f"song number {song_id} is the one for me")
    return {"id": song_id, "title": f"T{song_id}", "artist": "A", "tag": tag, "views": 1000 - song_id,
            "lyrics": lyrics}


def test_words():
    assert words("I'm on my way, baby!") == ["i'm", "on", "my", "way", "baby"]


def test_pick_line_skips_short_and_repeated_lines():
    song = fake_song(7, "pop")
    assert pick_line(song["lyrics"], random.Random(0)) == words("song number 7 is the one for me")


def test_pick_line_none_when_nothing_fits():
    assert pick_line("hey\nhey hey", random.Random(0)) is None


def test_change_one_word():
    out = change_one_word(LINE, random.Random(1))
    assert len(out) == len(LINE)
    assert out[0] == LINE[0]                                  # first word kept
    assert sum(a != b for a, b in zip(out, LINE)) == 1        # exactly one word different
    assert LINE == ["you", "are", "the", "light", "of", "my", "life"]   # input not modified


def test_drop_one_word():
    out = drop_one_word(LINE, random.Random(1))
    assert len(out) == len(LINE) - 1
    assert out[0] == LINE[0]


def test_make_queries_mix_of_types_and_genres():
    songs = [fake_song(i, tag) for i in range(10) for tag in ("pop", "rap", "rock", "rb", "country")]
    for i, s in enumerate(songs):
        s["id"] = i
    queries = make_queries(songs, n=30)
    assert len(queries) == 30
    assert Counter(q["type"] for q in queries) == {"exact": 10, "changed": 10, "missing": 10}
    assert len({q["song_id"] for q in queries}) == 30         # one query per song
    tags = Counter(songs[q["song_id"]]["tag"] for q in queries)
    assert set(tags.values()) == {6}                          # 6 songs from each of the 5 genres


def test_same_seed_same_queries():
    songs = [fake_song(i, "pop") for i in range(10)]
    assert make_queries(songs, n=3) == make_queries(songs, n=3)
