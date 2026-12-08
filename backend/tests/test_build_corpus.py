from scripts.build_corpus import top_songs

BASE = {"title": "t", "artist": "a", "year": "2000", "tag": "pop", "features": "{}",
        "lyrics": "la " * 25, "language": "en"}


def row(song_id, views, **extra):
    return {**BASE, "id": str(song_id), "views": str(views), **extra}


def test_keeps_most_viewed_first_and_skips_filtered_rows():
    rows = [row(1, 50), row(2, 900), row(3, 10), row(4, 700), row(5, 99999, tag="misc"),
            row(6, 88888, language="fr")]
    assert [s["id"] for s in top_songs(rows, 2)] == [2, 4]


def test_fewer_rows_than_n():
    assert [s["id"] for s in top_songs([row(1, 5), row(2, 7)], 10)] == [2, 1]
