from math import log

import pytest

from app.bm25 import bm25_search
from app.index import build_index


def tok(text):
    return text.lower().split()


def ids(index, query, **kw):
    return [doc_id for doc_id, _ in bm25_search(index, query, tok, **kw)]


# Worked by hand from TINY_SONGS with k1 = 1.5, b = 0.75, weights lyrics 1, title 2, artist 2 (N = 3).
# Average lengths: lyrics 14/3 = 4.6667, title 2, artist 2.
# "rain" is in song 2 only (df 1): idf = ln(1 + 2.5 / 1.5) = 0.98083
#   lyrics tf 2, len 4: 2 / (0.25 + 0.75 * 4 / 4.6667) = 2.24;  title tf 1, len 2: 2 * 1 / 1 = 2
#   f = 4.24;  score = 0.98083 * 4.24 * 2.5 / (4.24 + 1.5) = 1.8113
def test_score_worked_by_hand(tiny_index):
    assert bm25_search(tiny_index, "rain", tok) == [(2, pytest.approx(1.8113, abs=1e-4))]


def test_ranks_by_tf(tiny_index):
    # "love" (df 2, idf ln 1.6 = 0.4700): song 1 lyrics tf 2 + title tf 1 -> f = 2.24 + 2 = 4.24 -> 0.8680
    #                                     song 2 lyrics tf 1 -> f = 1.12 -> 0.4700 * 1.12 * 2.5 / 2.62 = 0.5023
    result = bm25_search(tiny_index, "love", tok)
    assert [d for d, _ in result] == [1, 2]
    assert result[0][1] == pytest.approx(0.8680, abs=1e-4)
    assert result[1][1] == pytest.approx(0.5023, abs=1e-4)


def test_one_field_matches_lab_formula():
    # lyrics only: must equal Lab 4's bm25_score, idf * f(k1+1) / (f + k1(1 - b + b dl/AVGDL))
    docs = {1: "a b a c", 2: "b c d e f g", 3: "a"}
    index = build_index([{"id": k, "lyrics": v} for k, v in docs.items()], tok)
    n, avgdl, k1, b = 3, 11 / 3, 1.5, 0.75

    def lab_score(doc_id):
        score = 0.0
        for t in ("a", "c"):
            f = docs[doc_id].split().count(t)
            if f:
                df = sum(t in d.split() for d in docs.values())
                dl = len(docs[doc_id].split())
                score += log((n - df + 0.5) / (df + 0.5) + 1) * (f * (k1 + 1)) / (f + k1 * (1 - b + b * dl / avgdl))
        return score

    assert dict(bm25_search(index, "a c", tok)) == {d: pytest.approx(lab_score(d)) for d in docs}


def test_title_match_beats_lyrics_match():
    index = build_index([{"id": 1, "title": "a", "lyrics": "x b"},
                         {"id": 2, "title": "x", "lyrics": "a b"}], tok)
    assert ids(index, "x") == [2, 1]
    s = dict(bm25_search(index, "x", tok, weights={"lyrics": 1, "title": 1, "artist": 1}))
    assert s[1] == pytest.approx(s[2])  # equal weights: same tf and same relative length, so a tie


def test_tf_saturates():
    index = build_index([{"id": i, "lyrics": "hey " * i} for i in (1, 10, 100)] + [{"id": 0, "lyrics": "no"}], tok)
    s = dict(bm25_search(index, "hey", tok, b=0))
    assert s[1] < s[10] < s[100] < 3 * s[1]  # 100x the words, far less than 100x the score


def test_b_controls_length_penalty():
    index = build_index([{"id": 1, "lyrics": "hey"}, {"id": 2, "lyrics": "hey " + "la " * 20},
                         {"id": 3, "lyrics": "no"}], tok)
    assert ids(index, "hey") == [1, 2]                    # same tf, the short song wins
    s = dict(bm25_search(index, "hey", tok, b=0))
    assert s[1] == pytest.approx(s[2])                    # b = 0: length ignored


def test_repeated_query_word_counts_once(tiny_index):
    assert bm25_search(tiny_index, "rain rain", tok) == bm25_search(tiny_index, "rain", tok)


def test_partial_match_is_returned(tiny_index):
    assert ids(tiny_index, "rain unknownword") == [2]


def test_ties_ordered_by_id():
    index = build_index([{"id": 9, "lyrics": "hey"}, {"id": 4, "lyrics": "hey"}, {"id": 5, "lyrics": "no"}], tok)
    assert ids(index, "hey") == [4, 9]


def test_no_results(tiny_index):
    assert ids(tiny_index, "unknownword") == []
    assert ids(tiny_index, "") == []
    assert ids(build_index([], tok), "hey") == []
