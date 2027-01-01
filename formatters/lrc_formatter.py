def format_timestamp(milliseconds: int) -> str:
    ms = max(0, int(milliseconds))

    minutes = ms // 60000
    seconds = (ms // 1000) % 60
    remainder_ms = ms % 1000

    return f"[{minutes:02d}:{seconds:02d}.{remainder_ms:03d}]"

def format_lrc(lyrics: dict) -> dict:
    if lyrics.get("synced") is False:
        return {
            "available": False,
            "content": None,
        }

    lines = lyrics.get("lines", [])

    if not lines:
        return {
            "available": False,
            "content": None,
        }

    output = []

    for line in lines:
        start = line.get("start")
        text = line.get("text", "")

        if start is None or not text:
            continue

        timestamp = format_timestamp(int(start))
        output.append(f"{timestamp}{text}")

    if not output:
        return {
            "available": False,
            "content": None,
        }

    return {
        "available": True,
        "content": "\n".join(output),
    }
