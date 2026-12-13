"""RK-04: result snippets and query-word highlighting (contract 1.4).

A lyric word is marked when tokenize() gives it a term of the query, so "raining" marks "rain" just as the
index matched it. Text is HTML-escaped piece by piece and the only tags added are <mark>.
"""
import html
import re

from app.tokenizer import tokenize

SNIPPET_WORDS = 20

# A word as written in the lyrics: accents and inner apostrophes belong to it, and so does the last one of "lovin'".
LETTER = r"(?:[^\W_]|[̀-ͯ])"
WORD = re.compile(rf"{LETTER}+(?:['’‘]{LETTER}+)*(?:(?<=in)['’‘])?", re.IGNORECASE)


def highlight(text, query):
    """The whole text, HTML-escaped, with <mark> around the words that match the query."""
    terms = set(tokenize(query))
    parts, end = [], 0
    for match in WORD.finditer(text):
        if terms.intersection(tokenize(match.group())):
            parts += [html.escape(text[end:match.start()]), f"<mark>{html.escape(match.group())}</mark>"]
            end = match.end()
    return "".join(parts) + html.escape(text[end:])


def snippet(lyrics, query):
    """The SNIPPET_WORDS words in a row that hold the most query terms, highlighted.

    Different terms count before repeats, and the earliest place wins a tie. A song that matched only by
    title or artist gets its first words.
    """
    words = lyrics.split()
    start = best_start(words, set(tokenize(query)))
    end = start + SNIPPET_WORDS
    text = highlight(" ".join(words[start:end]), query)
    return ("..." if start > 0 else "") + text + ("..." if end < len(words) else "")


def best_start(words, terms):
    """Position of the first word of the snippet."""
    hits = []  # (position, query terms in that word)
    for i, word in enumerate(words):
        found = terms.intersection(tokenize(word))
        if found:
            hits.append((i, found))
    if not hits:
        return 0

    best, best_score = None, (0, 0)
    for n, (first, _) in enumerate(hits):  # the best window can always start at a hit
        window = [hit for hit in hits[n:n + SNIPPET_WORDS] if hit[0] < first + SNIPPET_WORDS]
        score = (len(set().union(*(found for _, found in window))), len(window))
        if score > best_score:
            best, best_score = (first, window[-1][0]), score

    first, last = best
    spare = SNIPPET_WORDS - (last - first + 1)  # show some context on both sides of the match
    return max(0, min(first - spare // 2, len(words) - SNIPPET_WORDS))
