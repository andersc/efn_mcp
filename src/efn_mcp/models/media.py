"""Play and podcast episode Pydantic models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


MODEL_CONFIG = ConfigDict(
    populate_by_name=True,
    str_strip_whitespace=True,
    validate_assignment=True,
    extra="allow",
)


class PlayEpisode(BaseModel):
    """A video episode from EFN Play."""

    model_config = MODEL_CONFIG

    title: str = ""
    url: str
    slug: str = ""
    last_modified: datetime | None = None


class PodcastEpisode(BaseModel):
    """A podcast episode."""

    model_config = MODEL_CONFIG

    title: str = ""
    url: str
    slug: str = ""
    last_modified: datetime | None = None
