class LyricsAPIException(Exception):
    """Base exception for YouTube Music Lyrics API."""

    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code

        super().__init__(message)

class TrackNotFoundError(LyricsAPIException):
    """Raised when a track cannot be found."""

    def __init__(self, message: str = "Track not found"):
        super().__init__(
            message=message,
            code="TRACK_NOT_FOUND",
            status_code=404,
        )

class LyricsNotFoundError(LyricsAPIException):
    """Raised when lyrics cannot be found."""

    def __init__(self, message: str = "Lyrics not found"):
        super().__init__(
            message=message,
            code="LYRICS_NOT_FOUND",
            status_code=404,
        )

class InnerTubeError(LyricsAPIException):
    """Raised when YouTube Music InnerTube request fails."""

    def __init__(
        self,
        message: str = "Error connecting to YouTube Music",
        status_code: int = 502,
    ):
        super().__init__(
            message=message,
            code="INNERTUBE_ERROR",
            status_code=status_code,
        )

class InvalidFormatError(LyricsAPIException):
    """Raised when an unsupported lyrics format is requested."""

    def __init__(self, message: str = "Invalid lyrics format"):
        super().__init__(
            message=message,
            code="INVALID_FORMAT",
            status_code=400,
        )
