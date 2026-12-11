"""TX-01: text processing. The index and every ranker use the same tokenize(), for songs and for queries.

    tokenize("I'm lovin' the Summer Nights") -> ["love", "summer", "night"]

Order: lowercase and drop accents, expand contractions, split into words, remove stop words, stem.
A text made only of stop words ("The Who", "Let It Be") keeps them, so it can still be found.
"""
import re
import unicodedata

from app.stemmer import stem

WORD = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)*")
DROPPED_G = re.compile(r"(?<=[a-z]in)'(?![a-z0-9])")  # lovin' -> loving
IRREGULAR = {"can't": "can not", "won't": "will not", "shan't": "shall not", "ain't": "is not"}
SUFFIXES = (("n't", " not"), ("'re", " are"), ("'ve", " have"), ("'ll", " will"), ("'m", " am"),
            ("'d", " would"), ("'s", ""))

STOP_WORDS = frozenset("""
a about above after again against all am an and any are as at be because been before being below between
both but by can could did do does doing down during each few for from further had has have having he her
here hers herself him himself his how i if in into is it its itself just me more most my myself no nor not
of off on once only or other our ours ourselves out over own same shall she should so some such than that
the their theirs them themselves then there these they this those through to too under until up very was we
were what when where which while who whom why will with would you your yours yourself yourselves
""".split()) | frozenset("""
aint arent cant couldnt didnt doesnt dont hadnt hasnt havent im isnt ive shouldnt thats theres theyre
wasnt werent wont wouldnt youre youve youll
""".split())  # contractions typed without the apostrophe


def normalize(text):
    """Lowercase, strip accents (Beyoncé -> beyonce) and turn curly apostrophes into plain ones."""
    text = unicodedata.normalize("NFKD", text.lower().replace("’", "'").replace("‘", "'"))
    return "".join(c for c in text if not unicodedata.combining(c))


def expand(word):
    """One word with apostrophes -> its parts: "don't" -> ["do", "not"], "o'clock" -> ["oclock"]."""
    if "'" not in word:
        return [word]
    if word in IRREGULAR:
        return IRREGULAR[word].split()
    for suffix, full in SUFFIXES:
        if word.endswith(suffix):
            return (word[:-len(suffix)].replace("'", "") + full).split()
    return [word.replace("'", "")]


def tokenize(text):
    """str -> list of terms, in text order, repeats kept (the index counts them)."""
    text = DROPPED_G.sub("g", normalize(text))
    words = [part for word in WORD.findall(text) for part in expand(word)]
    kept = [w for w in words if w not in STOP_WORDS]
    return [stem(w) for w in (kept or words)]
