"""HTML content extraction service for EFN articles."""

from datetime import datetime

from bs4 import BeautifulSoup

from ..client import EFNClient
from ..client.endpoints import EFNEndpoint
from ..models.article import ArticleContent


class ContentService:
    """Service for fetching and parsing full article content from EFN."""

    def __init__(self, client: EFNClient):
        self._client = client

    async def get_article(self, slug: str) -> ArticleContent:
        """Fetch and parse a full article by its URL slug.

        Args:
            slug: Article URL slug (e.g., "borsen-rusar-efter-vapenvilan")

        Returns:
            ArticleContent with full text body
        """
        path = EFNEndpoint.ARTICLE.format(slug=slug)
        html = await self._client.get_text(path)
        return self._parse_article(html, slug)

    def _parse_article(self, html: str, slug: str) -> ArticleContent:
        """Parse article HTML into ArticleContent."""
        soup = BeautifulSoup(html, "lxml")

        # Extract title from og:title or <title> tag
        title = ""
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            title = og_title["content"]
            # Remove site suffix
            for suffix in [" | EFN.se", " - EFN"]:
                if title.endswith(suffix):
                    title = title[: -len(suffix)]
        elif soup.title:
            title = soup.title.string or ""

        # Extract canonical URL
        url = f"https://efn.se/{slug}"
        canonical = soup.find("link", rel="canonical")
        if canonical and canonical.get("href"):
            url = canonical["href"]

        # Extract published date from article:published_time or other meta tags
        published = None
        pub_meta = soup.find("meta", property="article:published_time")
        if pub_meta and pub_meta.get("content"):
            try:
                published = datetime.fromisoformat(pub_meta["content"])
            except (ValueError, TypeError):
                pass

        # Extract authors
        authors = []
        author_meta = soup.find("meta", attrs={"name": "author"})
        if author_meta and author_meta.get("content"):
            authors = [a.strip() for a in author_meta["content"].split(",")]

        # Extract article image
        image_url = None
        og_image = soup.find("meta", property="og:image")
        if og_image and og_image.get("content"):
            image_url = og_image["content"]

        # Extract article body text
        body = self._extract_body(soup)

        # Detect paywall
        is_paywall = self._detect_paywall(soup, body)

        return ArticleContent(
            title=title,
            slug=slug,
            url=url,
            body=body,
            published=published,
            authors=authors,
            image_url=image_url,
            is_paywall=is_paywall,
        )

    def _extract_body(self, soup: BeautifulSoup) -> str:
        """Extract article body text from HTML."""
        # Try common article content selectors
        article = (
            soup.find("article")
            or soup.find("div", class_=lambda c: c and "article" in c.lower() if c else False)
            or soup.find("main")
        )

        if article:
            # Remove navigation, headers, footers, scripts, ads
            for tag in article.find_all(
                ["nav", "header", "footer", "script", "style", "iframe", "aside", "figure"]
            ):
                tag.decompose()

            # Remove elements that are likely not article content
            for tag in article.find_all(
                class_=lambda c: c and any(
                    kw in c.lower()
                    for kw in ["nav", "menu", "sidebar", "ad-", "social", "share", "related", "newsletter"]
                ) if isinstance(c, str) else False
            ):
                tag.decompose()

            paragraphs = []
            for p in article.find_all(["p", "h2", "h3", "blockquote"]):
                text = p.get_text(strip=True)
                if text and len(text) > 5:
                    if p.name in ("h2", "h3"):
                        paragraphs.append(f"\n## {text}\n")
                    elif p.name == "blockquote":
                        paragraphs.append(f"> {text}")
                    else:
                        paragraphs.append(text)

            return "\n\n".join(paragraphs)

        # Fallback: try og:description
        og_desc = soup.find("meta", property="og:description")
        if og_desc and og_desc.get("content"):
            return og_desc["content"]

        return ""

    def _detect_paywall(self, soup: BeautifulSoup, body: str) -> bool:
        """Detect if the article is behind a paywall."""
        # Look for common paywall indicators
        paywall_indicators = [
            soup.find(class_=lambda c: c and "paywall" in c.lower() if isinstance(c, str) else False),
            soup.find(class_=lambda c: c and "premium" in c.lower() if isinstance(c, str) else False),
            soup.find(attrs={"data-paywall": True}),
        ]

        if any(paywall_indicators):
            return True

        # Very short body after extraction may indicate truncated paywall content
        if body and len(body) < 100:
            return True

        return False
