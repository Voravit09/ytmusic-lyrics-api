from pydantic import BaseModel, Field

class LyricsLine(BaseModel):
    id: int
    start: int | None = None
    end: int | None = None
    text: str

class LyricsTrack(BaseModel):
    videoId: str
    title: str | None = None
    artists: list[str] = Field(default_factory=list)
    album: str | None = None

class LyricsContent(BaseModel):
    available: bool
    content: str | None = None

class LyricsFormats(BaseModel):
    lrc: LyricsContent
    plain: LyricsContent

class LyricsDefaultResponse(BaseModel):
    success: bool = True
    track: LyricsTrack
    lyrics: LyricsFormats

class LyricsJSONResponse(BaseModel):
    success: bool = True
    synced: bool = False
    track: LyricsTrack
    lines: list[LyricsLine] = Field(
        default_factory=list,
    )
