"""EFN URL endpoint definitions."""

from enum import Enum


class EFNEndpoint(Enum):
    """EFN endpoints for news, sitemaps, and content."""

    # RSS Feed
    RSS_FEED = "/rss"

    # Sitemaps
    SITEMAP_INDEX = "/sitemaps/index.xml"
    SITEMAP_NEWS = "/sitemaps/news.xml"
    SITEMAP_ARTICLE = "/sitemaps/article/{page}/index.xml"
    SITEMAP_CATEGORY = "/sitemaps/category/0/index.xml"
    SITEMAP_PLAY_EPISODE = "/sitemaps/play-episode/{page}/index.xml"
    SITEMAP_PODCAST_EPISODE = "/sitemaps/podcast-episode/{page}/index.xml"

    # Content pages
    ARTICLE = "/{slug}"
    CATEGORY_PAGE = "/amne/{category}"

    def format(self, **kwargs: str | int) -> str:
        """Format endpoint path with variables."""
        return self.value.format(**kwargs)


BASE_URL = "https://efn.se"
