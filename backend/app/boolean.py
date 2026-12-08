"""RK-01: Boolean AND retrivieval over the index (contract 1.3)
A song matches a query term if the term appears in its lyrics, title OR artists.
A song is returned only if it matches EVERY query term (AND).
Matches are ordered by views (most viewed first); ties by id so the order is stable.
"""

from app.index import FIELDS


def docs_with_term(index, term):
    """Set of docs ins that contain `term` in any field."""
    found = set()
    for field in FIELDS:
        found |= index["fields"][field]["postings"].get(term, {}).keys()
    return found


def boolean_search(index, query, tokenize):
    """Return [(doc_id, score), ...] Boolean has no real score, so every match gets 1.0. """
    terms = set (tokenize(query))
    if not terms:
        return []

    # Start with the rarest term its set is smallest, so the intersection shrinks fastest.

    sets = sorted((docs_with_term(index, t) for t in terms), key=len)
    matches = sets[0]
    for s in sets[1:]:
        matches &= s
        if not matches:
            return []

    docs = index["docs"]
    ordered = sorted(matches, key=lambda d: (-(docs[d].get("views") or 0), d))
    return [(doc_id, 1.0) for doc_id in ordered]

    