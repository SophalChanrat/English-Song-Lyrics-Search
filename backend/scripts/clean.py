"""clean lyrics, drop very short ones and translation pages, merge live / remix / remaster copies."""
import re

LABEL = re.compile(r"\[[^\]\n]*\]"                         # [Chorus], [Verse 1: Eminem], *[Laughs]*
                   # cast labels split over lines, [HAMILTON/\nBURR]; multi-line [lower case] is sung backing vocals
                   r"|\[[^\]a-z]{0,100}/[^\]a-z]{0,100}\]"
                   r"|\((?i:(?:pre-)?(?:chorus|verse|hook|bridge|intro|outro|refrain))\b[^)\n]{0,40}\)")  # (Chorus)
NOTE = re.compile(r"\ALyrics from [^\n]*")                  # Genius note on the first line: "Lyrics from Snippets"
ZERO_WIDTH = re.compile(r"[\u200b-\u200d\u2060\ufeff]")  # invisible characters Genius leaves in words
# Titles in this dataset have their brackets stripped: "Old Town Road Remix", "Yesterday Remastered 2009", "Song Live at Wembley"
COPY = re.compile(r"[\s\-(\[]+(remix\b.*|remaster(ed)?\b.*|live\b(\s+(at|from|in|on)\b.*)?[)\]]?|version\s*[)\]]?)$", re.I)
MIN_WORDS = 20


def clean_text(text):
    """Remove zero-width characters and squeeze whitespace (titles, artists, one lyrics line)."""
    return " ".join(ZERO_WIDTH.sub("", text).split())


def clean_lyrics(text):
    """Drop section labels and lines with no letters or digits; keep line breaks and one blank line between stanzas."""
    lines = [clean_text(line) for line in LABEL.sub("", NOTE.sub("", text.lstrip())).split("\n")]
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


def lead_artist(artist):
    """'Billie Eilish & Justin Bieber' and 'Billie Eilish, Khalid' -> 'billie eilish'."""
    return re.split(r"\s*[&,]\s*|\s+(?:feat|ft)\.?\s+", artist.lower())[0]


def copy_key(song, known):
    """(base title, lead artist). A copy whose base title still has extra words ('Shape of You Stormzy Remix')
    is shortened to the longest word prefix that is another song's key ('shape of you')."""
    base, artist = base_title(song["title"]), lead_artist(song["artist"])
    if base != song["title"].lower():
        words = base.split()
        for n in range(len(words) - 1, 0, -1):
            if (" ".join(words[:n]), artist) in known:
                return " ".join(words[:n]), artist
    return base, artist


def merge_copies(songs):
    """songs sorted most viewed first -> (kept, merged): one song per (base title, lead artist), the most viewed.
    merged holds (dropped song, kept song) pairs."""
    known = {(base_title(s["title"]), lead_artist(s["artist"])) for s in songs}
    seen, kept, merged = {}, [], []
    for song in songs:
        key = copy_key(song, known)
        if key in seen:
            merged.append((song, seen[key]))
        else:
            seen[key] = song
            kept.append(song)
    return kept, merged
