import pytest

from app.index import build_index
from app.tfidf import tfidf_norms, tfidf_search


def tok(text):
    return text.lower().split()


def ids(index, query):
    return [doc_id for doc_id, _ in tfidf_search(index, query, tok)]


# Worked by hand from TINY_SONGS (title + artist + lyrics as one bag, N = 3, natural log).
# Song 2 terms: rain tf 3 (df 1), cold/grey/sky/falls tf 1 (df 1), love tf 1 (df 2).
#   w(rain) = (1 + ln 3) * ln 3 = 2.3056; |d2| = sqrt(2.3056^2 + 4 * 1.0986^2 + 0.4055^2) = 3.2106
#   a one-term query has unit length, so cosine = 2.3056 / 3.2106 = 0.7181
def test_score_worked_by_hand(tiny_index):
    assert tfidf_search(tiny_index, "rain", tok) == [(2, pytest.approx(0.7181, abs=1e-4))]


def test_ranks_by_cosine(tiny_index):
    # love: song 1 tf 3 -> 0.3558, song 2 tf 1 -> 0.1263
    result = tfidf_search(tiny_index, "love", tok)
    assert [d for d, _ in result] == [1, 2]
    assert result[0][1] == pytest.approx(0.3558, abs=1e-4)
    assert result[1][1] == pytest.approx(0.1263, abs=1e-4)


def test_rare_term_outweighs_common_term(tiny_index):
    # "night" is in songs 1 and 3 (df 2), "neon" only in song 3 (df 1)
    assert ids(tiny_index, "night neon") == [3, 1]


def test_partial_match_is_returned(tiny_index):
    # unlike Boolean AND, a song needs only one query term
    assert ids(tiny_index, "rain unknownword") == [2]


def test_term_in_every_song_scores_nothing():
    index = build_index([{"id": 1, "lyrics": "la x"}, {"id": 2, "lyrics": "la y"}], tok)
    assert ids(index, "la") == []          # idf = log(2 / 2) = 0


def test_ties_ordered_by_id():
    index = build_index([{"id": 9, "lyrics": "hey"}, {"id": 4, "lyrics": "hey"}, {"id": 5, "lyrics": "no"}], tok)
    assert ids(index, "hey") == [4, 9]


def test_no_results(tiny_index):
    assert ids(tiny_index, "unknownword") == []
    assert ids(tiny_index, "") == []


def test_precomputed_norms_give_same_result(tiny_index):
    norms = tfidf_norms(tiny_index)
    assert tfidf_search(tiny_index, "love night", tok, norms) == tfidf_search(tiny_index, "love night", tok)
