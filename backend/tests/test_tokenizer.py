import pytest

from app.stemmer import stem
from app.tokenizer import tokenize


# Examples from Porter's paper, run through all the steps.
@pytest.mark.parametrize("word, expected", [
    ("caresses", "caress"), ("ponies", "poni"), ("cats", "cat"),
    ("feed", "feed"), ("agreed", "agre"), ("plastered", "plaster"), ("motoring", "motor"), ("sing", "sing"),
    ("hopping", "hop"), ("falling", "fall"), ("filing", "file"),
    ("happy", "happi"), ("sky", "sky"),
    ("relational", "relat"), ("generalizations", "gener"), ("hopefulness", "hope"),
    ("adjustment", "adjust"), ("adoption", "adopt"),
    ("rate", "rate"), ("cease", "ceas"), ("controll", "control"),
    ("is", "is"),
])
def test_stem(word, expected):
    assert stem(word) == expected


def test_lowercase_and_punctuation():
    assert tokenize("Rain, RAIN... rain-drops!\n(night)") == ["rain", "rain", "rain", "drop", "night"]


@pytest.mark.parametrize("text", ["don't", "don’t", "dont", "I'm", "you've", "we'll", "can't", "ain't"])
def test_contractions_of_stop_words_disappear(text):
    assert tokenize(f"{text} cry") == ["cry"]


def test_contractions_keep_the_main_word():
    assert tokenize("summer's o'clock rock'n'roll") == ["summer", "oclock", "rocknrol"]


def test_dropped_g():
    assert tokenize("lovin' dancin’ cabin") == ["love", "danc", "cabin"]


def test_accents_and_digits():
    assert tokenize("Beyoncé 1999") == ["beyonc", "1999"]


def test_stop_words_removed_but_not_when_nothing_else_is_left():
    assert tokenize("The City of Lights") == ["citi", "light"]
    assert tokenize("The Who") == ["the", "who"]


@pytest.mark.parametrize("text", ["", "   ", "?! ... —"])
def test_no_words(text):
    assert tokenize(text) == []
