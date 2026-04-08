"""Sitemap parsing service for EFN news, categories, and media."""

from datetime import datetime, timezone

from defusedxml import ElementTree as ET

from ..client import EFNClient
from ..client.endpoints import EFNEndpoint
from ..models.article import NewsArticle
from ..models.category import Category
from ..models.media import PlayEpisode, PodcastEpisode

SITEMAP_NS = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}
NEWS_NS = {"news": "http://www.google.com/schemas/sitemap-news/0.9"}


class SitemapService:
    """Service for parsing EFN sitemaps."""

    def __init__(self, client: EFNClient):
        self._client = client

    async def get_breaking_news(
        self,
        hours: int = 6,
        limit: int = 20,
    ) -> list[NewsArticle]:
        """Get recent articles from the news sitemap.

        Args:
            hours: Only return articles from the last N hours
            limit: Maximum number of articles to return

        Returns:
            List of NewsArticle objects sorted by recency
        """
        xml_text = await self._client.get_text(EFNEndpoint.SITEMAP_NEWS.value)
        articles = self._parse_news_sitemap(xml_text)

        if hours > 0:
            cutoff = datetime.now(timezone.utc).replace(
                tzinfo=None
            ) - __import__("datetime").timedelta(hours=hours)
            articles = [
                a for a in articles
                if a.published and a.published.replace(tzinfo=None) >= cutoff
            ]

        articles.sort(key=lambda a: a.published or datetime.min, reverse=True)
        return articles[:limit]

    async def get_categories(self) -> list[Category]:
        """Get all available news categories from the category sitemap.

        Returns:
            List of Category objects
        """
        xml_text = await self._client.get_text(EFNEndpoint.SITEMAP_CATEGORY.value)
        return self._parse_category_sitemap(xml_text)

    async def get_play_episodes(self, limit: int = 20) -> list[PlayEpisode]:
        """Get latest video episodes from play sitemaps.

        Args:
            limit: Maximum number of episodes to return

        Returns:
            List of PlayEpisode objects sorted by recency
        """
        episodes: list[PlayEpisode] = []
        # Fetch most recent sitemap pages (highest numbers = most recent)
        for page in range(11, max(-1, 11 - 3), -1):
            try:
                path = EFNEndpoint.SITEMAP_PLAY_EPISODE.format(page=page)
                xml_text = await self._client.get_text(path)
                episodes.extend(self._parse_play_sitemap(xml_text))
                if len(episodes) >= limit:
                    break
            except Exception:
                continue

        episodes.sort(
            key=lambda e: e.last_modified or datetime.min, reverse=True
        )
        return episodes[:limit]

    async def get_podcast_episodes(self, limit: int = 20) -> list[PodcastEpisode]:
        """Get latest podcast episodes from podcast sitemaps.

        Args:
            limit: Maximum number of episodes to return

        Returns:
            List of PodcastEpisode objects sorted by recency
        """
        episodes: list[PodcastEpisode] = []
        for page in range(1, -1, -1):
            try:
                path = EFNEndpoint.SITEMAP_PODCAST_EPISODE.format(page=page)
                xml_text = await self._client.get_text(path)
                episodes.extend(self._parse_podcast_sitemap(xml_text))
            except Exception:
                continue

        episodes.sort(
            key=lambda e: e.last_modified or datetime.min, reverse=True
        )
        return episodes[:limit]

    async def get_articles_by_category(
        self,
        category_slug: str,
        limit: int = 20,
    ) -> list[NewsArticle]:
        """Get articles for a specific category using the RSS feed with category filter.

        Falls back to news sitemap if RSS doesn't have enough matching articles.

        Args:
            category_slug: Category slug (e.g., "analys", "ravaror")
            limit: Maximum number of articles

        Returns:
            List of NewsArticle objects
        """
        from .news_service import NewsService

        news_svc = NewsService(self._client)
        articles = await news_svc.get_latest_news(category=category_slug, limit=limit)
        return articles

    # --- Internal parsers ---

    def _parse_news_sitemap(self, xml_text: str) -> list[NewsArticle]:
        """Parse news sitemap XML."""
        root = ET.fromstring(xml_text.encode("utf-8"))
        articles = []

        for url_elem in root.findall("ns:url", SITEMAP_NS):
            loc = url_elem.findtext("ns:loc", "", SITEMAP_NS)
            news_elem = url_elem.find("news:news", NEWS_NS)

            title = ""
            published = None
            if news_elem is not None:
                title = news_elem.findtext("news:title", "", NEWS_NS)
                pub_str = news_elem.findtext("news:publication_date", "", NEWS_NS)
                if pub_str:
                    try:
                        published = datetime.fromisoformat(pub_str)
                    except (ValueError, TypeError):
                        pass

            slug = loc.rstrip("/").rsplit("/", 1)[-1] if loc else ""

            articles.append(
                NewsArticle(
                    title=title,
                    url=loc,
                    slug=slug,
                    published=published,
                )
            )

        return articles

    def _parse_category_sitemap(self, xml_text: str) -> list[Category]:
        """Parse category sitemap XML."""
        root = ET.fromstring(xml_text.encode("utf-8"))
        categories = []
        seen_slugs: set[str] = set()

        for url_elem in root.findall("ns:url", SITEMAP_NS):
            loc = url_elem.findtext("ns:loc", "", SITEMAP_NS)
            lastmod_str = url_elem.findtext("ns:lastmod", "", SITEMAP_NS)

            last_modified = None
            if lastmod_str:
                try:
                    last_modified = datetime.fromisoformat(lastmod_str)
                except (ValueError, TypeError):
                    pass

            slug = loc.rstrip("/").rsplit("/", 1)[-1] if loc else ""
            name = slug.replace("-", " ").title()

            if slug and slug not in seen_slugs:
                seen_slugs.add(slug)
                categories.append(
                    Category(
                        name=name,
                        slug=slug,
                        url=loc,
                        last_modified=last_modified,
                    )
                )

        return categories

    def _parse_play_sitemap(self, xml_text: str) -> list[PlayEpisode]:
        """Parse play episode sitemap XML."""
        root = ET.fromstring(xml_text.encode("utf-8"))
        episodes = []

        for url_elem in root.findall("ns:url", SITEMAP_NS):
            loc = url_elem.findtext("ns:loc", "", SITEMAP_NS)
            lastmod_str = url_elem.findtext("ns:lastmod", "", SITEMAP_NS)

            last_modified = None
            if lastmod_str:
                try:
                    last_modified = datetime.fromisoformat(lastmod_str)
                except (ValueError, TypeError):
                    pass

            slug = loc.rstrip("/").rsplit("/", 1)[-1] if loc else ""
            title = slug.replace("-", " ").title() if slug else ""

            episodes.append(
                PlayEpisode(
                    title=title,
                    url=loc,
                    slug=slug,
                    last_modified=last_modified,
                )
            )

        return episodes

    def _parse_podcast_sitemap(self, xml_text: str) -> list[PodcastEpisode]:
        """Parse podcast episode sitemap XML."""
        root = ET.fromstring(xml_text.encode("utf-8"))
        episodes = []

        for url_elem in root.findall("ns:url", SITEMAP_NS):
            loc = url_elem.findtext("ns:loc", "", SITEMAP_NS)
            lastmod_str = url_elem.findtext("ns:lastmod", "", SITEMAP_NS)

            last_modified = None
            if lastmod_str:
                try:
                    last_modified = datetime.fromisoformat(lastmod_str)
                except (ValueError, TypeError):
                    pass

            slug = loc.rstrip("/").rsplit("/", 1)[-1] if loc else ""
            title = slug.replace("-", " ").title() if slug else ""

            episodes.append(
                PodcastEpisode(
                    title=title,
                    url=loc,
                    slug=slug,
                    last_modified=last_modified,
                )
            )

        return episodes
