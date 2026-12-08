from app.boolean import boolean_search


def tok(text):
    return text.lower().split()


def ids(index, query):
    return [doc_id for doc_id, _ in boolean_search(index, query, tok)]


def test_single_term_ordered_by_views(tiny_index):
    # "love" is in song 1 (900 views) and song 2 (500 views)
    assert ids(tiny_index, "love") == [1, 2]
    # "night" is in song 3 (1200 views) and song 1 (900 views)
    assert ids(tiny_index, "night") == [3, 1]


def test_and_needs_every_term(tiny_index):
    assert ids(tiny_index, "love night") == [1]   # only song 1 has both
    assert ids(tiny_index, "love city") == []     # no song has both


def test_matches_title_and_artist(tiny_index):
    assert ids(tiny_index, "rain") == [2]          # lyrics and title of song 2, listed once
    assert ids(tiny_index, "neon") == [3]          # artist only
    assert ids(tiny_index, "neon night") == [3]    # artist + lyrics together


def test_case_and_repeats(tiny_index):
    assert ids(tiny_index, "LOVE love") == [1, 2]


def test_no_results(tiny_index):
    assert ids(tiny_index, "unknownword") == []
    assert ids(tiny_index, "") == []


def test_score_shape(tiny_index):
    assert boolean_search(tiny_index, "love", tok) == [(1, 1.0), (2, 1.0)]