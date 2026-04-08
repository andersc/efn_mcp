"""Expert analysis and recommendation MCP tools."""

from fastmcp import Context

from .. import mcp
from ..client import EFNClient
from ..services import NewsService


@mcp.tool()
async def get_analyst_picks(
    ctx: Context,
    limit: int = 10,
) -> list[dict]:
    """Get analyst stock recommendations ("aktierekar") from EFN.

    Returns articles tagged with stock recommendation content — analyst
    buy/sell/hold opinions on specific stocks. Complements Avanza's
    quantitative data with qualitative analyst perspectives.

    Args:
        ctx: MCP context for logging
        limit: Maximum number of articles (default: 10)

    Returns:
        List of analyst recommendation articles with title, description,
        URL, slug, published date, and categories.

    Examples:
        Get latest analyst picks:
        >>> get_analyst_picks()
    """
    ctx.info("Fetching analyst stock recommendations")

    async with EFNClient() as client:
        service = NewsService(client)
        # Search for articles in the "aktierekar" or "analys" categories
        articles = await service.get_latest_news(category="aktierekar", limit=limit)
        if len(articles) < limit:
            analys_articles = await service.get_latest_news(
                category="analys", limit=limit - len(articles)
            )
            # Avoid duplicates
            seen = {a.guid for a in articles}
            for a in analys_articles:
                if a.guid not in seen:
                    articles.append(a)
                    seen.add(a.guid)

    ctx.info(f"Retrieved {len(articles)} analyst recommendation articles")
    return [a.model_dump(exclude_none=True) for a in articles[:limit]]


@mcp.tool()
async def get_market_commentary(
    ctx: Context,
    limit: int = 10,
) -> list[dict]:
    """Get expert market commentary and columns from EFN.

    Returns krönikor (columns) and kommentarer (commentary) written by
    EFN's financial journalists and market experts. Provides sentiment,
    outlook, and narrative context for market movements.

    Args:
        ctx: MCP context for logging
        limit: Maximum number of articles (default: 10)

    Returns:
        List of commentary articles with title, description, URL, and categories.

    Examples:
        Get latest expert columns:
        >>> get_market_commentary()
    """
    ctx.info("Fetching market commentary")

    async with EFNClient() as client:
        service = NewsService(client)
        articles = await service.get_latest_news(category="krönika", limit=limit)
        if len(articles) < limit:
            kommentar = await service.get_latest_news(
                category="kommentar", limit=limit - len(articles)
            )
            seen = {a.guid for a in articles}
            for a in kommentar:
                if a.guid not in seen:
                    articles.append(a)
                    seen.add(a.guid)

    ctx.info(f"Retrieved {len(articles)} commentary articles")
    return [a.model_dump(exclude_none=True) for a in articles[:limit]]


@mcp.tool()
async def get_report_commentary(
    ctx: Context,
    limit: int = 10,
) -> list[dict]:
    """Get quarterly report commentary and analysis from EFN.

    Returns expert analysis of company earnings reports — commentary on
    quarterly results, revenue surprises, margin changes, and forward guidance.
    Useful during reporting season to understand expert interpretation of results.

    Args:
        ctx: MCP context for logging
        limit: Maximum number of articles (default: 10)

    Returns:
        List of report commentary articles with title, description, URL, and categories.

    Examples:
        Get earnings report analysis:
        >>> get_report_commentary()
    """
    ctx.info("Fetching quarterly report commentary")

    async with EFNClient() as client:
        service = NewsService(client)
        articles = await service.get_latest_news(
            category="kvartalsrapporter", limit=limit
        )
        if len(articles) < limit:
            rapport = await service.get_latest_news(
                category="rapportkommentar", limit=limit - len(articles)
            )
            seen = {a.guid for a in articles}
            for a in rapport:
                if a.guid not in seen:
                    articles.append(a)
                    seen.add(a.guid)

    ctx.info(f"Retrieved {len(articles)} report commentary articles")
    return [a.model_dump(exclude_none=True) for a in articles[:limit]]
