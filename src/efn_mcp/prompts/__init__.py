"""EFN MCP prompts for guided analysis workflows."""

from .. import mcp


@mcp.prompt()
def market_news_briefing() -> str:
    """Generate a comprehensive morning market news briefing.

    Guides the AI to create a structured market briefing using EFN news tools.
    """
    return """You are creating a morning market briefing using EFN news data.

Follow these steps:
1. Call get_latest_news() to get today's headlines
2. Call get_market_commentary() to get expert takes
3. Call get_breaking_news(hours=12) for any overnight developments

Structure your briefing as:
## Marknadsöversikt (Market Overview)
- Top 3-5 most important stories
- Key market-moving events

## Experternas syn (Expert View)
- Notable commentary or columns
- Market sentiment indicators

## Att bevaka (Watch List)
- Upcoming events, earnings, or developments mentioned in the news

Keep it concise and actionable. All content is in Swedish — present it naturally."""


@mcp.prompt()
def company_news_roundup(company_name: str) -> str:
    """Find and analyze all recent news about a specific company.

    Args:
        company_name: Name of the company to research
    """
    return f"""Research recent news coverage for {company_name} using EFN.

Follow these steps:
1. Call get_latest_news() and scan for articles mentioning {company_name}
2. Call get_analyst_picks() to check for any analyst recommendations
3. Call get_report_commentary() to check for any earnings analysis
4. For relevant articles, call get_article(slug) to read the full text

Present your findings as:
## Senaste nyheterna om {company_name}
- Summary of each relevant article

## Analytikernas syn
- Any analyst recommendations or target prices

## Sammanfattning
- Overall sentiment and key takeaways

If using Avanza MCP alongside, cross-reference with quantitative stock data."""


@mcp.prompt()
def sector_news_analysis(sector: str) -> str:
    """Analyze recent news for a specific sector.

    Args:
        sector: Sector to analyze (e.g., "fastigheter", "energi", "teknik")
    """
    return f"""Analyze recent news and commentary for the {sector} sector using EFN.

Follow these steps:
1. Call search_news_by_topic(topic="{sector}") for sector-specific articles
2. Call get_latest_news() and filter for {sector}-related content
3. Call get_analyst_picks() for any sector-relevant recommendations
4. Read full articles with get_article(slug) for the most important ones

Present as:
## {sector.title()} — Senaste nyheterna
- Key developments and trends

## Bolagsspecifikt
- Company-specific news within the sector

## Trender och utsikter
- Macro trends affecting the sector
- Expert outlook

Use list_categories() if you need to verify the exact category slug."""
