"""Category Pydantic models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


MODEL_CONFIG = ConfigDict(
    populate_by_name=True,
    str_strip_whitespace=True,
    validate_assignment=True,
    extra="allow",
)


class Category(BaseModel):
    """A news category/topic from the category sitemap."""

    model_config = MODEL_CONFIG

    name: str
    slug: str
    url: str
    last_modified: datetime | None = None
