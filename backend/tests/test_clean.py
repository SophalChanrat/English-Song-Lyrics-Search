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


def test_clean_lyrics_drops_round_bracket_labels_split_labels_and_genius_note():
    text = "Lyrics from Snippets\n\n(Chorus)\nHey\n[ELDER GRANT/\nELDER CROSS]\nOh (Chorus until end)\n(not a label)"
    assert clean_lyrics(text) == "Hey\n\nOh\n(not a label)"
    assert clean_lyrics("I sing lyrics from my heart") == "I sing lyrics from my heart"  # only a first-line note
    assert clean_lyrics("Hey\n[Got this drank\nin my cup]") == "Hey\n[Got this drank\nin my cup]"  # sung backing vocals


def test_base_title_strips_trailing_version():
    assert base_title("Irreplaceable Rap Version") == "irreplaceable rap"
    assert base_title("Shawty in Love Version 1") == "shawty in love version 1"  # "version" must end the title
    assert base_title("A Different Version of Me") == "a different version of me"


def test_merge_copies_by_lead_artist_and_title_prefix():
    songs = [{"id": 1, "title": "bad guy", "artist": "Billie Eilish"},
             {"id": 2, "title": "bad guy", "artist": "Billie Eilish & Justin Bieber"},
             {"id": 3, "title": "Shape of You Stormzy Remix", "artist": "Ed Sheeran"},   # more viewed than the original
             {"id": 4, "title": "Shape of You", "artist": "Ed Sheeran"},
             {"id": 5, "title": "Sweet Dreams", "artist": "Eurythmics"},
             {"id": 6, "title": "Sweet Dreams", "artist": "Marilyn Manson"},            # a cover: kept
             {"id": 7, "title": "Hello Kitty", "artist": "Avril Lavigne"},             # not a copy: never shortened
             {"id": 8, "title": "Hello", "artist": "Avril Lavigne"}]
    kept, merged = merge_copies(songs)
    assert [s["id"] for s in kept] == [1, 3, 5, 6, 7, 8]
    assert [(d["id"], k["id"]) for d, k in merged] == [(2, 1), (4, 3)]
