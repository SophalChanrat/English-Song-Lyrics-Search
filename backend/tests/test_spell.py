from app.spell import SpellChecker, edit_distance, words


def test_edit_distance():
    assert edit_distance("rain", "rain") == 0
    assert edit_distance("rain", "rian") == 1  # a swap counts once
    assert edit_distance("rain", "train") == 1
    assert edit_distance("rain", "sunshine") == 3  # stops past the limit


def test_words():
    assert words("Dancin' in the DARK") == ["dancin", "in", "the", "dark"]


def test_correct():
    checker = SpellChecker({"dancing": 40, "dark": 90, "dank": 3, "rain": 50, "drak": 1})
    assert checker.correct_word("dancign") == "dancing"
    assert checker.correct_word("drak") == "dark"  # seen once only: a typo; "dark" beats "dank" by count
    assert checker.correct_word("rain") == "rain"
    assert checker.correct_word("rn") == "rn"  # too short to guess
    assert checker.correct("dancign in the drak") == "dancing in the dark"
    assert checker.correct("rain") is None
