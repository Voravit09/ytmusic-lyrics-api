def format_txt(lyrics: dict) -> dict:
    plain_text = lyrics.get("plainText")

    if not plain_text:
        lines = lyrics.get("lines", [])

        plain_text = "\n".join(
            line.get("text", "")
            for line in lines
            if line.get("text")
        )

    if not plain_text:
        return {
            "available": False,
            "content": None,
        }

    return {
        "available": True,
        "content": plain_text.strip(),
    }
