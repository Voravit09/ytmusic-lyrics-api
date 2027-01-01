def milliseconds_to_lrc(milliseconds: int) -> str:
    if milliseconds < 0:
        raise ValueError("Milliseconds must be non-negative")

    total_centiseconds = milliseconds // 10

    minutes, remainder = divmod(
        total_centiseconds,
        6000,
    )

    seconds, centiseconds = divmod(
        remainder,
        100,
    )

    return f"[{minutes:02d}:{seconds:02d}.{centiseconds:02d}]"

def milliseconds_to_timestamp(milliseconds: int) -> str:
    if milliseconds < 0:
        raise ValueError("Milliseconds must be non-negative")

    total_seconds = milliseconds // 1000

    hours, remainder = divmod(
        total_seconds,
        3600,
    )

    minutes, seconds = divmod(
        remainder,
        60,
    )

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

def timestamp_to_milliseconds(timestamp: str) -> int:
    parts = timestamp.strip().split(":")

    if len(parts) not in (2, 3):
        raise ValueError("Invalid timestamp format")

    try:
        if len(parts) == 2:
            minutes = int(parts[0])
            seconds = float(parts[1])
            total_seconds = minutes * 60 + seconds

        else:
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds = float(parts[2])
            total_seconds = hours * 3600 + minutes * 60 + seconds

        if total_seconds < 0:
            raise ValueError("Timestamp must be non-negative")

        return round(total_seconds * 1000)

    except (TypeError, ValueError) as exc:
        raise ValueError("Invalid timestamp format") from exc
