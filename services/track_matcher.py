from difflib import SequenceMatcher
import re
import unicodedata

VERSION_PENALTY_KEYWORDS = (
    "live session",
    "live",
    "cover",
    "karaoke",
    "คาราโอเกะ",
    "instrumental",
    "sped up",
    "slowed",
    "reverb",
    "acoustic",
    "remix",
    "แสดงสด",
    "บันทึกการแสดงสด",
)

def normalize_text(value: str | None) -> str:
    if not value:
        return ""

    value = unicodedata.normalize("NFKC", value)
    value = value.casefold()

    cleaned_chars = []
    for ch in value:
        cat = unicodedata.category(ch)
        if cat[0] in ("L", "N", "M") or ch.isspace():
            cleaned_chars.append(ch)
        else:
            cleaned_chars.append(" ")

    value = "".join(cleaned_chars)
    value = re.sub(r"\s+", " ", value)

    return value.strip()

def calculate_similarity(
    target: str | None,
    candidate: str | None,
) -> float:
    target_text = normalize_text(target)
    candidate_text = normalize_text(candidate)

    if not target_text or not candidate_text:
        return 0.0

    if target_text == candidate_text:
        return 1.0

    if target_text in candidate_text or candidate_text in target_text:
        shorter = min(len(target_text), len(candidate_text))
        longer = max(len(target_text), len(candidate_text))
        contain_score = 0.7 + 0.3 * (shorter / longer)
    else:
        contain_score = 0.0

    target_words = set(target_text.split())
    candidate_words = set(candidate_text.split())
    union = target_words | candidate_words
    jaccard = (len(target_words & candidate_words) / len(union)) if union else 0.0

    seq_ratio = SequenceMatcher(None, target_text, candidate_text).ratio()

    return max(jaccard, seq_ratio, contain_score)

def _version_penalty(target_title: str | None, candidate_title: str | None) -> float:
    if not candidate_title:
        return 0.0

    target_norm = normalize_text(target_title)
    candidate_norm = normalize_text(candidate_title)

    for kw in VERSION_PENALTY_KEYWORDS:
        if kw in candidate_norm and kw not in target_norm:
            return 0.12

    return 0.0

def score_track(
    track: dict,
    title: str | None = None,
    artist: str | None = None,
    album: str | None = None,
    prefer_studio: bool = False,
) -> float:
    score = 0.0
    total_weight = 0.0

    candidate_title = track.get("title")
    candidate_artists = track.get("artists") or []
    candidate_artist_str = track.get("artist")

    fields = [
        (title, candidate_title, 0.6),
        (album, track.get("album"), 0.1),
    ]

    for target, candidate, weight in fields:
        if target:
            score += calculate_similarity(target, candidate) * weight
            total_weight += weight

    if artist:
        artist_score = calculate_similarity(artist, candidate_artist_str)
        for a in candidate_artists:
            artist_score = max(artist_score, calculate_similarity(artist, a))
        score += artist_score * 0.3
        total_weight += 0.3

    if total_weight == 0:
        return 0.0

    final_score = score / total_weight

    if prefer_studio:
        final_score = max(0.0, final_score - _version_penalty(title, candidate_title))

    return final_score

def rank_matches(
    results: list[dict],
    title: str | None = None,
    artist: str | None = None,
    album: str | None = None,
    min_score: float = 0.35,
    prefer_studio: bool = False,
) -> list[dict]:
    """
    Filter and rank tracks that match or are similar to the given query fields.
    """
    if not results:
        return []

    scored_results = []
    for track in results:
        s = score_track(
            track,
            title=title,
            artist=artist,
            album=album,
            prefer_studio=prefer_studio,
        )
        if s >= min_score:
            scored_results.append((s, track))

    scored_results.sort(key=lambda item: item[0], reverse=True)
    return [track for _, track in scored_results]

def find_best_match(
    results: list[dict],
    title: str | None = None,
    artist: str | None = None,
    album: str | None = None,
) -> dict | None:
    ranked = rank_matches(
        results,
        title=title,
        artist=artist,
        album=album,
        min_score=0.35,
        prefer_studio=True,
    )
    return ranked[0] if ranked else None
