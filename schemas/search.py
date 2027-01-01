from pydantic import BaseModel, Field

from schemas.track import Track

class SearchResponse(BaseModel):
    success: bool = True
    results: list[Track] = Field(
        default_factory=list,
    )
