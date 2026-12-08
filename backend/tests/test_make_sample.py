from scripts.make_sample import to_record

LYRICS = "[Chorus]\n" + "love love summer night " * 5
ROW = {"id": "7", "title": "Summer\u200b Love", "artist": "The Waves", "year": "2008", "tag": "pop",
       "views": "900", "features": "{}", "lyrics": LYRICS, "language": "en"}


def test_keeps_and_cleans_english_song_in_range():
    assert to_record(ROW) == {"id": 7, "title": "Summer Love", "artist": "The Waves", "year": 2008,
                              "tag": "pop", "views": 900, "lyrics": ("love love summer night " * 5).strip()}


def test_drops_other_language_old_year_short_lyrics_translation_bad_number():
    assert to_record({**ROW, "language": "fr"}) is None
    assert to_record({**ROW, "year": "1955"}) is None
    assert to_record({**ROW, "lyrics": "[Instrumental]"}) is None
    assert to_record({**ROW, "artist": "Genius English Translations"}) is None
    assert to_record({**ROW, "views": ""}) is None
