import pytest

from app.index import build_index

# Made-up songs (no real lyrics). Rankers work out expected scores by hand from these tokens.
TINY_SONGS = [
    {"id": 1, "title": "Summer Love", "artist": "The Waves", "year": 2008, "tag": "pop", "views": 900,
     "lyrics": "love love summer night"},
    {"id": 2, "title": "Cold Rain", "artist": "Grey Sky", "year": 1995, "tag": "rock", "views": 500,
     "lyrics": "rain falls rain love"},
    {"id": 3, "title": "City Lights", "artist": "Neon Road", "year": 2015, "tag": "pop", "views": 1200,
     "lyrics": "lights of the city at night"},
]


@pytest.fixture
def tiny_index():
    # shortcut: lower + split stands in for the TX-01 tokenizer; rankers only see terms either way.
    return build_index(TINY_SONGS, lambda text: text.lower().split())
