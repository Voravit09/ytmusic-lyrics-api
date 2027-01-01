import re
import unicodedata

ARTIST_SPLIT_PATTERN = re.compile(
    r"\s*(?:"
    r"ร่วมกับ|"
    r"ฟีท\.?|"
    r"\bfeat\.?|\bfeaturing|\bft\.?|"
    r"\bwith\b|"
    r"&|"
    r",|"
    r"[×]"
    r")\s*"
    r"|\s+(?:และ|กับ|and|x|X)\s+",
    re.IGNORECASE,
)

TITLE_FEAT_PATTERN = re.compile(
    r"[\(\[\{]?\s*(?:ร่วมกับ|ฟีท\.?|feat\.?|featuring|ft\.?)\s+([^\)\]\}\n]+)[\)\]\}]?",
    re.IGNORECASE,
)

NOISE_ARTIST_LABELS = {
    "topic",
    "official",
    "vevo",
    "เพลง",
    "วิดีโอ",
    "song",
    "video",
}

def normalize_text(text: str | None) -> str:
    if not text:
        return ""

    text = unicodedata.normalize("NFKC", text)
    text = text.casefold()
    text = re.sub(r"\s+", " ", text)

    return text.strip()

def clean_text(text: str | None) -> str:
    if not text:
        return ""

    text = unicodedata.normalize("NFC", text)

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    lines = [
        line.rstrip()
        for line in text.split("\n")
    ]

    return "\n".join(lines).strip()

def remove_html_tags(text: str | None) -> str:
    if not text:
        return ""

    text = re.sub(
        r"<[^>]+>",
        "",
        text,
    )

    return text.strip()

def collapse_spaces(text: str | None) -> str:
    if not text:
        return ""

    return re.sub(
        r"[ \t]+",
        " ",
        text,
    ).strip()

def split_artists(
    artist_text: str | None,
    title_text: str | None = None,
) -> list[str]:
    """
    Split combined artist strings and featured-artist clauses from the title
    into a deduplicated list of individual artist names.
    """
    raw_names: list[str] = []

    if artist_text and isinstance(artist_text, str):
        for part in ARTIST_SPLIT_PATTERN.split(artist_text):
            cleaned = collapse_spaces(part.strip(" \t\r\n-–—•·"))
            if cleaned:
                raw_names.append(cleaned)

    if title_text and isinstance(title_text, str):
        for match in TITLE_FEAT_PATTERN.finditer(title_text):
            feat_clause = match.group(1).strip()
            for part in ARTIST_SPLIT_PATTERN.split(feat_clause):
                cleaned = collapse_spaces(part.strip(" \t\r\n-–—•·()[]{}"))
                if cleaned:
                    raw_names.append(cleaned)

    artists: list[str] = []
    seen: set[str] = set()

    for name in raw_names:
        key = normalize_text(name)
        if not key or key in NOISE_ARTIST_LABELS or key in seen:
            continue
        seen.add(key)
        artists.append(name)

    return artists
