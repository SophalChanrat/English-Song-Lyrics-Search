from scripts.clean import base_title, clean_lyrics, clean_text, is_translation, merge_copies, too_short


def test_clean_lyrics_drops_labels_and_empty_lines_keeps_stanzas():
    text = "[Intro]\n*[Laughs]*\nHey\u2005there  \n\n\n\n[Verse 1: Someone]\nOh oh\u200b oh\n(...)"
    assert clean_lyrics(text) == "Hey there\n\nOh oh oh"


def test_clean_text():
    assert clean_text("\u200braindrops  an\u00a0angel ") == "raindrops an angel"


def test_too_short_and_translation():
    assert too_short("one two three")
    assert not too_short("word " * 20)
    assert is_translation("Genius English Translations")
    assert not is_translation("Geniuses of Rock")


def test_base_title():
    assert base_title("Old Town Road Remix") == "old town road"
    assert base_title("Work REMIX") == "work"
    assert base_title("Yesterday Remastered 2009") == "yesterday"
    assert base_title("Yellow Live at Glastonbury") == "yellow"
    assert base_title("Song (Live)") == "song"
    assert base_title("Long Live A$AP") == "long live a$ap"          # "live" mid-title is a word, not a version
    assert base_title("I Dont Wanna Live Forever") == "i dont wanna live forever"
    assert base_title("BTS - MIC Drop") == "bts - mic drop"
    assert base_title("Remix") == "remix"


def test_merge_copies_keeps_most_viewed_per_title_and_artist():
    songs = [{"id": 1, "title": "Old Town Road Remix", "artist": "Lil Nas X"},
             {"id": 2, "title": "Old Town Road", "artist": "Lil Nas X"},
             {"id": 3, "title": "Old Town Road", "artist": "Someone Else"}]
    kept, merged = merge_copies(songs)
    assert [s["id"] for s in kept] == [1, 3]
    assert [(d["id"], k["id"]) for d, k in merged] == [(2, 1)]
