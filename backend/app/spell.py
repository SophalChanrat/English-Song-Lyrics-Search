"""Spelling correction for query words that the corpus has (almost) never seen. Ported from the old project."""
from collections import defaultdict

from app.tokenizer import WORD, normalize


def words(text):
    """Raw lowercase words, before stop words and stemming: "Dancin' Queen" -> ["dancin", "queen"]."""
    text = text.lower()
    return WORD.findall(text if text.isascii() else normalize(text))  # normalize() is slow; ASCII needs none of it


def edit_distance(a, b, limit=2):
    """Levenshtein distance with adjacent swaps counted as one edit.
    Returns limit + 1 as soon as the distance is known to exceed the limit."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    prev2, prev = None, list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
            if prev2 and i > 1 and j > 1 and ca == b[j - 2] and a[i - 2] == cb:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
        if min(cur) > limit:
            return limit + 1
        prev2, prev = prev, cur
    return prev[-1]


class SpellChecker:
    RARE = 2  # a query word in fewer songs than this is treated as a typo

    def __init__(self, vocab, min_df=3):
        """vocab: raw word -> number of songs that contain it. Only words in min_df songs are offered as fixes."""
        self.vocab = vocab
        self.buckets = defaultdict(list)  # (first letter, length) -> [(word, df)], so a word is compared with few others
        for w, df in vocab.items():
            if df >= min_df and w.isalpha():
                self.buckets[(w[0], len(w))].append((w, df))

    def correct_word(self, w):
        if len(w) < 4 or not w.isalpha() or self.vocab.get(w, 0) >= self.RARE:
            return w
        limit = 1 if len(w) <= 5 else 2
        best, best_key = w, None
        for n in range(len(w) - limit, len(w) + limit + 1):
            for cand, df in self.buckets.get((w[0], n), ()):
                d = edit_distance(w, cand, limit)
                if d <= limit:
                    key = (d, -df)  # closest first, then the most common word
                    if best_key is None or key < best_key:
                        best, best_key = cand, key
        return best

    def correct(self, query):
        """Return the corrected query, or None when nothing changed."""
        raw = words(query)
        fixed = [self.correct_word(w) for w in raw]
        return " ".join(fixed) if fixed != raw else None
