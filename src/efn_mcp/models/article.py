"""Article and news Pydantic models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


MODEL_CONFIG = ConfigDict(
    populate_by_name=True,
    str_strip_whitespace=True,
    validate_assignment=True,
    extra="allow",
)


class NewsArticle(BaseModel):
    """An article from the RSS feed or news sitemap."""

    model_config = MODEL_CONFIG

    guid: str = ""
    title: str
    description: str = ""
    url: str
    slug: str = ""
    published: datetime | None = None
    categories: list[str] = Field(default_factory=list)
    image_url: str | None = None


class ArticleContent(BaseModel):
    """Full article content extracted from HTML page."""

    model_config = MODEL_CONFIG

    title: str
    slug: str
    url: str
    body: str
    published: datetime | None = None
    authors: list[str] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)
    image_url: str | None = None
    is_paywall: bool = False
