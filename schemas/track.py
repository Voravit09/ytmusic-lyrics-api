from pydantic import BaseModel, ConfigDict, Field

class Track(BaseModel):
    model_config = ConfigDict(
        extra="ignore",
    )

    videoId: str
    title: str
    artists: list[str] = Field(default_factory=list)
    album: str | None = None
    duration: str | None = None
    thumbnail: str | None = None
