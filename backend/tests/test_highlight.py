import re

import pytest

from app.highlight import SNIPPET_WORDS, highlight, snippet


@pytest.mark.parametrize("text, query, expected", [
    ("Rain on the train", "rain", "<mark>Rain</mark> on the train"),  # whole words, original case kept
    ("it rains, raining", "rained", "it <mark>rains</mark>, <mark>raining</mark>"),  # same stem
    ("the rain and the sun", "the rain", "the <mark>rain</mark> and the sun"),  # stop words are not marked
    ("the who and the what", "the who", "<mark>the</mark> <mark>who</mark> and <mark>the</mark> what"),
    ("Lovin’ you", "love", "<mark>Lovin’</mark> you"),
    ("he said 'sun'", "sun", "he said &#x27;<mark>sun</mark>&#x27;"),  # quotes stay outside
    ("the rain's gone", "rain", "the <mark>rain&#x27;s</mark> gone"),
    ("a café, a cafe\u0301", "cafe", "a <mark>café</mark>, a <mark>cafe\u0301</mark>"),
    ("rain-soaked\nrain", "rain", "<mark>rain</mark>-soaked\n<mark>rain</mark>"),  # line breaks kept
    ("no match here", "zebra", "no match here"),
    ("rain", "", "rain"),
    ("", "rain", ""),
])
def test_highlight(text, query, expected):
    assert highlight(text, query) == expected


def test_only_mark_tags_are_added():
    html = highlight("<script>rain</script> & <mark>fog</mark> amp", "script mark amp <b>")
    assert set(re.findall(r"<[^>]*>", html)) == {"<mark>", "</mark>"}
    assert html.replace("<mark>", "").replace("</mark>", "") == (
        "&lt;script&gt;rain&lt;/script&gt; &amp; &lt;mark&gt;fog&lt;/mark&gt; amp")


def song(**words):
    """100 filler words "w0 w1 ..." with some replaced: song(w50="rain")."""
    return " ".join(words.get(f"w{i}", f"w{i}") for i in range(100))


def test_snippet_shows_the_match_with_context():
    text = snippet(song(w50="rain"), "rain")
    assert text.startswith("...w41 ") and text.endswith(" w60...")
    assert "w49 <mark>rain</mark> w51" in text
    assert len(text.split()) == SNIPPET_WORDS


def test_snippet_prefers_different_terms_over_repeats():
    text = snippet(song(w10="rain", w11="rain", w12="rain", w70="rain", w75="window"), "rain window")
    assert "<mark>window</mark>" in text


def test_snippet_prefers_more_repeats_then_the_earliest():
    assert "w71" in snippet(song(w10="rain", w70="rain", w72="rain"), "rain")
    assert "w11" in snippet(song(w10="rain", w70="rain"), "rain")


def test_snippet_at_the_edges():
    start, end = snippet(song(w0="rain"), "rain"), snippet(song(w99="rain"), "rain")
    assert start.startswith("<mark>rain</mark> w1 ") and start.endswith("w19...")
    assert end.startswith("...w80 ") and end.endswith("w98 <mark>rain</mark>")


def test_snippet_keeps_matches_a_full_window_apart():
    text = snippet(song(w40="rain", w59="window"), "rain window")
    assert text.startswith("...<mark>rain</mark>") and text.endswith("<mark>window</mark>...")


def test_snippet_without_a_match_is_the_start():
    assert snippet(song(), "zebra") == " ".join(f"w{i}" for i in range(SNIPPET_WORDS)) + "..."
    assert snippet("just\na short  song", "") == "just a short song"
    assert snippet("", "rain") == ""
