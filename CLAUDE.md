# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Persona

You are a senior Python developer with deep expertise in MCP (Model Context Protocol) and the FastMCP framework. You write clean, idiomatic Python code following modern best practices.

## FastMCP Documentation

For comprehensive FastMCP documentation, reference: https://gofastmcp.com/llms-full.txt

Key FastMCP concepts:
- **Tools**: Functions exposed to LLMs via `@mcp.tool` decorator
- **Resources**: Data exposed via `@mcp.resource` decorator
- **Prompts**: Reusable prompt templates via `@mcp.prompt` decorator
- **Context**: Access request context via `Context` parameter for logging

## Project Overview

This is an MCP server for EFN (Ekonomikanalen och Finansmagasinet) built with FastMCP 3.0 and Python 3.12. It provides 10 tools for accessing Swedish financial news and analysis — no authentication required.

**Designed to complement avanza-mcp** (quantitative market data) with qualitative editorial content. There is zero overlap — EFN MCP handles news, analysis, and media; Avanza MCP handles prices, charts, and financials.

## Commands

```bash
# Install dependencies
uv sync

# Install with dev dependencies
uv sync --all-extras

# Run the MCP server
uv run efn-mcp

# Run all tests
uv run pytest tests/

# Run unit tests only (fast, mocked)
uv run pytest tests/unit -v

# Run integration tests (hits real EFN)
uv run pytest tests/integration -v
```

## Architecture

```
src/efn_mcp/
├── __init__.py              # FastMCP server instance, entry point
├── client/
│   ├── base.py              # Async httpx client with retry logic
│   ├── endpoints.py         # EFN URL definitions
│   └── exceptions.py        # Custom exceptions (EFNAPIError, etc.)
├── services/
│   ├── news_service.py      # RSS feed parsing
│   ├── sitemap_service.py   # Sitemap parsing (news, categories, episodes)
│   └── content_service.py   # HTML article text extraction
├── tools/
│   ├── news.py              # News tools (get_latest_news, get_article, etc.)
│   ├── analysis.py          # Analysis tools (analyst picks, commentary)
│   └── media.py             # Media tools (play, podcast episodes)
├── models/
│   ├── article.py           # NewsArticle, ArticleContent
│   ├── category.py          # Category
│   └── media.py             # PlayEpisode, PodcastEpisode
├── resources/               # MCP resources (usage docs)
└── prompts/                 # MCP prompts (briefings, analysis workflows)
```

## Data Sources

- **RSS Feed** (`/rss`): Structured articles with categories, descriptions, dates
- **News Sitemap** (`/sitemaps/news.xml`): Recent articles for breaking news
- **Category Sitemap** (`/sitemaps/category/0/index.xml`): All 80+ topics
- **Play Sitemaps** (`/sitemaps/play-episode/{0-11}/index.xml`): Video episodes
- **Podcast Sitemaps** (`/sitemaps/podcast-episode/{0-1}/index.xml`): Audio
- **Article Pages** (`/{slug}`): Full HTML articles (SSR, scrapable)

## Key Design Patterns

### Tool Pattern
```python
@mcp.tool()
async def get_something(ctx: Context, param: str) -> list[dict]:
    ctx.info(f"Fetching: {param}")
    async with EFNClient() as client:
        service = SomeService(client)
        result = await service.get_something(param)
    return [r.model_dump(exclude_none=True) for r in result]
```

### HTTP Client with Retry
Uses tenacity for automatic retries on timeouts and connection errors. Does NOT retry on 4xx.

### XML Parsing
Uses defusedxml for safe XML parsing of RSS and sitemaps.

### HTML Parsing
Uses BeautifulSoup + lxml for article text extraction with paywall detection.

## Available Tools

**News:** get_latest_news, get_article, get_breaking_news, search_news_by_topic, list_categories

**Analysis:** get_analyst_picks, get_market_commentary, get_report_commentary

**Media:** get_play_episodes, get_podcast_episodes
