"""News and article MCP tools."""

from fastmcp import Context

from .. import mcp
from ..client import EFNClient
from ..services import ContentService, NewsService, SitemapService


@mcp.tool()
async def get_latest_news(
    ctx: Context,
    category: str | None = None,
    limit: int = 20,
) -> list[dict]:
    """Get the latest financial news articles from EFN.

    Returns articles from EFN's RSS feed with title, description, categories,
    publication date, and URL. Perfect for getting a quick overview of today's
    financial news in Sweden.

    Args:
        ctx: MCP context for logging
        category: Optional category filter (e.g., "Börs och finans", "Råvaror",
                  "Wall Street", "Stockholmsbörsen"). Case-insensitive partial match.
        limit: Maximum number of articles to return (default: 20)

    Returns:
        List of news articles, each containing:
        - title: Article headline
        - description: Brief summary
        - url: Full article URL
        - slug: URL slug for use with get_article()
        - published: Publication timestamp
        - categories: List of category tags
        - image_url: Article image URL

    Examples:
        Get all latest news:
        >>> get_latest_news()

        Get commodity news:
        >>> get_latest_news(category="Råvaror")

        Get stock market news:
        >>> get_latest_news(category="Börs och finans", limit=10)
    """
    ctx.info(f"Fetching latest news (category={category}, limit={limit})")

    async with EFNClient() as client:
        service = NewsService(client)
        articles = await service.get_latest_news(category=category, limit=limit)

    ctx.info(f"Retrieved {len(articles)} articles")
    return [a.model_dump(exclude_none=True) for a in articles]


@mcp.tool()
async def get_article(
    ctx: Context,
    slug: str,
) -> dict:
    """Get the full text content of a specific EFN article.

    Fetches and parses the complete article text from EFN. Use the slug from
    get_latest_news() or get_breaking_news() results to read full articles.

    Args:
        ctx: MCP context for logging
        slug: Article URL slug (e.g., "borsen-rusar-efter-vapenvilan").
              This is the last part of the article URL.

    Returns:
        Full article content including:
        - title: Article headline
        - body: Full article text (clean markdown-like format)
        - url: Full article URL
        - published: Publication timestamp
        - authors: List of author names
        - categories: Category tags
        - is_paywall: Whether content requires subscription

    Examples:
        Read a specific article:
        >>> get_article(slug="borsen-rusar-efter-vapenvilan")
    """
    ctx.info(f"Fetching article: {slug}")

    async with EFNClient() as client:
        service = ContentService(client)
        article = await service.get_article(slug)

    if article.is_paywall:
        ctx.info(f"Article '{slug}' appears to be behind paywall")
    else:
        ctx.info(f"Retrieved article: {article.title} ({len(article.body)} chars)")

    return article.model_dump(exclude_none=True)


@mcp.tool()
async def get_breaking_news(
    ctx: Context,
    hours: int = 6,
    limit: int = 20,
) -> list[dict]:
    """Get the most recent breaking news from EFN's news sitemap.

    Returns articles published within the last N hours, sorted by recency.
    Uses the Google News sitemap which is updated frequently.

    Args:
        ctx: MCP context for logging
        hours: Only include articles from the last N hours (default: 6)
        limit: Maximum number of articles to return (default: 20)

    Returns:
        List of recent news articles with title, URL, slug, and published date.

    Examples:
        Get news from the last hour:
        >>> get_breaking_news(hours=1)

        Get today's news:
        >>> get_breaking_news(hours=24)
    """
    ctx.info(f"Fetching breaking news (last {hours} hours)")

    async with EFNClient() as client:
        service = SitemapService(client)
        articles = await service.get_breaking_news(hours=hours, limit=limit)

    ctx.info(f"Retrieved {len(articles)} breaking news articles")
    return [a.model_dump(exclude_none=True) for a in articles]


@mcp.tool()
async def search_news_by_topic(
    ctx: Context,
    topic: str,
    limit: int = 20,
) -> list[dict]:
    """Search for news articles about a specific topic/category.

    Searches the EFN RSS feed for articles matching the given topic.
    Topics correspond to EFN's category tags (use list_categories() to see all).

    Args:
        ctx: MCP context for logging
        topic: Topic to search for. Examples: "analys", "råvaror", "valutor",
               "räntor", "kvartalsrapporter", "fastigheter", "energi",
               "krypto", "Wall Street", "Stockholmsbörsen"
        limit: Maximum number of articles (default: 20)

    Returns:
        List of matching articles with title, description, URL, and categories.

    Examples:
        Find commodity news:
        >>> search_news_by_topic(topic="råvaror")

        Find quarterly report analysis:
        >>> search_news_by_topic(topic="kvartalsrapporter")
    """
    ctx.info(f"Searching news by topic: {topic}")

    async with EFNClient() as client:
        service = NewsService(client)
        articles = await service.get_latest_news(category=topic, limit=limit)

    ctx.info(f"Found {len(articles)} articles for topic '{topic}'")
    return [a.model_dump(exclude_none=True) for a in articles]


@mcp.tool()
async def list_categories(
    ctx: Context,
) -> list[dict]:
    """List all available news categories/topics on EFN.

    Returns all 80+ topic categories that can be used with search_news_by_topic().
    Categories cover sectors, asset classes, regions, and special topics.

    Args:
        ctx: MCP context for logging

    Returns:
        List of categories, each with:
        - name: Human-readable category name
        - slug: URL slug for filtering
        - url: Full category page URL
        - last_modified: When category was last updated

    Examples:
        >>> list_categories()
    """
    ctx.info("Fetching all news categories")

    async with EFNClient() as client:
        service = SitemapService(client)
        categories = await service.get_categories()

    ctx.info(f"Retrieved {len(categories)} categories")
    return [c.model_dump(exclude_none=True) for c in categories]
