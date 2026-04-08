"""EFN MCP resources."""

from .. import mcp


@mcp.resource("efn://docs/usage")
def usage_guide() -> str:
    """Comprehensive usage guide for AI assistants using EFN MCP Server."""
    return """# EFN MCP Server — Usage Guide

## Overview
EFN MCP provides Swedish financial news, expert analysis, and market commentary.
It complements Avanza MCP (quantitative data) with qualitative editorial content.

## Available Tools

### News & Articles
- `get_latest_news(category?, limit?)` — Latest articles from RSS feed
- `get_article(slug)` — Full article text by URL slug
- `get_breaking_news(hours?)` — Most recent articles from news sitemap
- `search_news_by_topic(topic)` — Articles for a specific topic/category
- `list_categories()` — All 80+ available news categories

### Expert Analysis
- `get_analyst_picks(limit?)` — Stock recommendations ("aktierekar")
- `get_market_commentary(limit?)` — Expert columns and commentary
- `get_report_commentary(limit?)` — Quarterly earnings analysis

### Video & Podcasts
- `get_play_episodes(limit?)` — Börslunch and other video episodes
- `get_podcast_episodes(limit?)` — Podcast episodes

## Typical Workflows

### Morning Market Briefing
1. Call `get_latest_news()` for today's headlines
2. Call `get_market_commentary()` for expert takes
3. Combine into a summary for the user

### Company Research (with Avanza MCP)
1. Avanza: `search_instruments("Volvo")` → get stock data
2. EFN: `search_news_by_topic("aktier")` or `get_latest_news()` → find Volvo news
3. EFN: `get_article(slug)` → read full article
4. Combine quantitative + qualitative analysis

### Sector Analysis
1. Call `search_news_by_topic("fastigheter")` for real estate news
2. Call `get_analyst_picks()` for recommendations
3. Cross-reference with Avanza stock data

## Notes
- All content is in Swedish
- Some articles may require EFN subscription (paywall)
- EFN uses Infront for market data (15-min delay) — use Avanza MCP for prices
"""


@mcp.resource("efn://docs/quick-start")
def quick_start() -> str:
    """Quick reference for common EFN MCP tasks."""
    return """# EFN MCP — Quick Start

## Get today's news
get_latest_news()

## Read a specific article
get_article(slug="borsen-rusar-efter-vapenvilan")

## News by topic
search_news_by_topic(topic="råvaror")

## Expert picks
get_analyst_picks()

## See all topics
list_categories()
"""
