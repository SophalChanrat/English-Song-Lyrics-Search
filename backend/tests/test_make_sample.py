from scripts.make_sample import to_record

ROW = {"id": "7", "title": "Summer Love", "artist": "The Waves", "year": "2008", "tag": "pop",
       "views": "900", "features": "{}", "lyrics": "love love summer night", "language": "en"}


def test_keeps_english_song_in_range():
    assert to_record(ROW) == {"id": 7, "title": "Summer Love", "artist": "The Waves", "year": 2008,
                              "tag": "pop", "views": 900, "lyrics": "love love summer night"}


def test_drops_other_language_old_year_empty_lyrics_bad_number():
    assert to_record({**ROW, "language": "fr"}) is None
    assert to_record({**ROW, "year": "1955"}) is None
    assert to_record({**ROW, "lyrics": "  "}) is None
    assert to_record({**ROW, "views": ""}) is None
