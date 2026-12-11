"""Porter stemmer (M.F. Porter, "An algorithm for suffix stripping", 1980), the original rules.

stem() expects one lowercase word. Words of one or two letters are returned unchanged.
Terms in the paper: the measure m of a stem is the number of vowel-then-consonant groups in it.
"""
from functools import lru_cache

STEP_2 = (
    ("ational", "ate"), ("tional", "tion"), ("enci", "ence"), ("anci", "ance"), ("izer", "ize"),
    ("abli", "able"), ("alli", "al"), ("entli", "ent"), ("eli", "e"), ("ousli", "ous"),
    ("ization", "ize"), ("ation", "ate"), ("ator", "ate"), ("alism", "al"), ("iveness", "ive"),
    ("fulness", "ful"), ("ousness", "ous"), ("aliti", "al"), ("iviti", "ive"), ("biliti", "ble"),
)
STEP_3 = (
    ("icate", "ic"), ("ative", ""), ("alize", "al"), ("iciti", "ic"), ("ical", "ic"), ("ful", ""), ("ness", ""),
)
STEP_4 = (
    "al", "ance", "ence", "er", "ic", "able", "ible", "ant", "ement", "ment", "ent",
    "ion", "ou", "ism", "ate", "iti", "ous", "ive", "ize",
)


def is_consonant(word, i):
    if word[i] in "aeiou":
        return False
    if word[i] == "y":  # a consonant at the start or after a vowel: "yes", "toy"; a vowel in "sky"
        return i == 0 or not is_consonant(word, i - 1)
    return True


def measure(stem_):
    forms = "".join("c" if is_consonant(stem_, i) else "v" for i in range(len(stem_)))
    return forms.count("vc")


def has_vowel(stem_):
    return any(not is_consonant(stem_, i) for i in range(len(stem_)))


def ends_double_consonant(word):
    return len(word) >= 2 and word[-1] == word[-2] and is_consonant(word, len(word) - 1)


def ends_cvc(word):
    """Consonant, vowel, consonant, where the last one is not w, x or y: "hop", not "snow"."""
    n = len(word)
    return (n >= 3 and is_consonant(word, n - 3) and not is_consonant(word, n - 2)
            and is_consonant(word, n - 1) and word[-1] not in "wxy")


def step_1a(word):  # plurals
    if word.endswith(("sses", "ies")):
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def step_1b(word):  # -ed and -ing
    if word.endswith("eed"):
        return word[:-1] if measure(word[:-3]) > 0 else word
    for suffix in ("ed", "ing"):
        if word.endswith(suffix):
            base = word[:-len(suffix)]
            break
    else:
        return word
    if not has_vowel(base):
        return word
    if base.endswith(("at", "bl", "iz")):
        return base + "e"
    if ends_double_consonant(base) and base[-1] not in "lsz":
        return base[:-1]
    if measure(base) == 1 and ends_cvc(base):
        return base + "e"
    return base


def step_1c(word):
    if word.endswith("y") and has_vowel(word[:-1]):
        return word[:-1] + "i"
    return word


def replace_longest(word, rules):
    """Steps 2 and 3: only the longest matching suffix counts, and it is replaced if m > 0."""
    for suffix, new in sorted(rules, key=lambda r: -len(r[0])):
        if word.endswith(suffix):
            base = word[:-len(suffix)]
            return base + new if measure(base) > 0 else word
    return word


def step_4(word):
    for suffix in sorted(STEP_4, key=len, reverse=True):
        if word.endswith(suffix):
            base = word[:-len(suffix)]
            if suffix == "ion" and not base.endswith(("s", "t")):
                return word
            return base if measure(base) > 1 else word
    return word


def step_5(word):  # final -e and -ll
    if word.endswith("e"):
        base = word[:-1]
        m = measure(base)
        if m > 1 or (m == 1 and not ends_cvc(base)):
            word = base
    if word.endswith("ll") and measure(word) > 1:
        word = word[:-1]
    return word


@lru_cache(maxsize=200_000)  # the corpus repeats the same words millions of times
def stem(word):
    if len(word) <= 2:
        return word
    word = step_1c(step_1b(step_1a(word)))
    word = replace_longest(replace_longest(word, STEP_2), STEP_3)
    return step_5(step_4(word))
