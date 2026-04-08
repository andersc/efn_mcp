"""Video and podcast MCP tools."""

from fastmcp import Context

from .. import mcp
from ..client import EFNClient
from ..services import SitemapService


@mcp.tool()
async def get_play_episodes(
    ctx: Context,
    limit: int = 10,
) -> list[dict]:
    """Get latest EFN Play video episodes.

    Returns recent video episodes including Börslunch (daily market show with
    expert guests), EFN Sverige (business reportage), and EFN Vetenskap
    (science and research).

    Args:
        ctx: MCP context for logging
        limit: Maximum number of episodes to return (default: 10)

    Returns:
        List of video episodes, each with:
        - title: Episode title
        - url: Episode URL on EFN
        - slug: URL slug
        - last_modified: When episode was last updated

    Examples:
        Get latest Börslunch episodes:
        >>> get_play_episodes(limit=5)
    """
    ctx.info("Fetching EFN Play episodes")

    async with EFNClient() as client:
        service = SitemapService(client)
        episodes = await service.get_play_episodes(limit=limit)

    ctx.info(f"Retrieved {len(episodes)} play episodes")
    return [e.model_dump(exclude_none=True) for e in episodes]


@mcp.tool()
async def get_podcast_episodes(
    ctx: Context,
    limit: int = 10,
) -> list[dict]:
    """Get latest EFN podcast episodes.

    Returns recent podcast episodes from shows including:
    - Börssurr: Market discussions with power brokers and decision makers
    - Mammons Rike: Unique perspectives on economics, society, and human drivers
    - Världsekonomin: Global macroeconomic trends and developments

    Args:
        ctx: MCP context for logging
        limit: Maximum number of episodes to return (default: 10)

    Returns:
        List of podcast episodes, each with:
        - title: Episode title
        - url: Episode URL on EFN
        - slug: URL slug
        - last_modified: When episode was last updated

    Examples:
        Get latest podcast episodes:
        >>> get_podcast_episodes(limit=5)
    """
    ctx.info("Fetching EFN podcast episodes")

    async with EFNClient() as client:
        service = SitemapService(client)
        episodes = await service.get_podcast_episodes(limit=limit)

    ctx.info(f"Retrieved {len(episodes)} podcast episodes")
    return [e.model_dump(exclude_none=True) for e in episodes]
