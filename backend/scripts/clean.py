"""clean lyrics, drop very short ones and translation pages, merge live / remix / remaster copies."""
import re

LABEL = re.compile(r"\[[^\]\n]*\]")                        # [Chorus], [Verse 1: Eminem], *[Laughs]*
ZERO_WIDTH = re.compile(r"[​-‍⁠﻿]")
# Titles in this dataset have their brackets stripped: "Old Town Road Remix", "Yesterday Remastered 2009", "Song Live at Wembley"
COPY = re.compile(r"[\s\-(\[]+(remix\b.*|remaster(ed)?\b.*|live\b(\s+(at|from|in|on)\b.*)?[)\]]?)$", re.I)
MIN_WORDS = 20


def clean_text(text):
    """Remove zero-width characters and squeeze whitespace (titles, artists, one lyrics line)."""
    return " ".join(ZERO_WIDTH.sub("", text).split())


def clean_lyrics(text):
    """Drop section labels and lines with no letters or digits; keep line breaks and one blank line between stanzas."""
    lines = [clean_text(line) for line in LABEL.sub("", text).split("\n")]
    lines = [line if any(c.isalnum() for c in line) else "" for line in lines]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def is_translation(artist):
    """Genius lists translation and romanization pages under artists like 'Genius English Translations'."""
    return artist.lower().startswith("genius ")


def too_short(lyrics):
    return len(lyrics.split()) < MIN_WORDS


def base_title(title):
    """'Yesterday Remastered 2009' and 'Yesterday Live' -> 'yesterday'. A title that is only 'Remix' stays as it is."""
    return COPY.sub("", title).strip().lower() or title.lower()


def merge_copies(songs):
    """songs sorted most viewed first -> (kept, merged): one song per (base title, artist), the most viewed.
    merged holds (dropped song, kept song) pairs."""
    seen, kept, merged = {}, [], []
    for song in songs:
        key = (base_title(song["title"]), song["artist"].lower())
        if key in seen:
            merged.append((song, seen[key]))
        else:
            seen[key] = song
            kept.append(song)
    return kept, merged
