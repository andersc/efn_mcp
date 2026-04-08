"""RSS feed parsing service for EFN news articles."""

from datetime import datetime
from email.utils import parsedate_to_datetime

from defusedxml import ElementTree as ET

from ..client import EFNClient
from ..client.endpoints import EFNEndpoint
from ..models.article import NewsArticle


class NewsService:
    """Service for parsing the EFN RSS feed."""

    def __init__(self, client: EFNClient):
        self._client = client

    async def get_latest_news(
        self,
        category: str | None = None,
        limit: int = 20,
    ) -> list[NewsArticle]:
        """Fetch latest news from the RSS feed.

        Args:
            category: Optional category to filter by (case-insensitive)
            limit: Maximum number of articles to return

        Returns:
            List of NewsArticle objects
        """
        xml_text = await self._client.get_text(EFNEndpoint.RSS_FEED.value)
        articles = self._parse_rss(xml_text)

        if category:
            cat_lower = category.lower()
            articles = [
                a for a in articles
                if any(cat_lower in c.lower() for c in a.categories)
            ]

        return articles[:limit]

    def _parse_rss(self, xml_text: str) -> list[NewsArticle]:
        """Parse RSS XML into NewsArticle objects."""
        root = ET.fromstring(xml_text.encode("utf-8"))
        channel = root.find("channel")
        if channel is None:
            return []

        articles = []
        ns = {"media": "http://search.yahoo.com/mrss/"}

        for item in channel.findall("item"):
            title = item.findtext("title", "")
            link = item.findtext("link", "")
            description = item.findtext("description", "")
            guid = item.findtext("guid", "")

            pub_date_str = item.findtext("pubDate")
            published = None
            if pub_date_str:
                try:
                    published = parsedate_to_datetime(pub_date_str)
                except (ValueError, TypeError):
                    pass

            categories = [cat.text for cat in item.findall("category") if cat.text]

            image_url = None
            media_content = item.find("media:content", ns)
            if media_content is not None:
                media_type = media_content.get("type", "")
                if media_type.startswith("image/"):
                    image_url = media_content.get("url")

            slug = link.rstrip("/").rsplit("/", 1)[-1] if link else ""

            articles.append(
                NewsArticle(
                    guid=guid,
                    title=title,
                    description=description,
                    url=link,
                    slug=slug,
                    published=published,
                    categories=categories,
                    image_url=image_url,
                )
            )

        return articles
