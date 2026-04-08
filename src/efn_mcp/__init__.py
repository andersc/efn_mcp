"""EFN MCP Server - Swedish Financial News & Analysis via FastMCP.

This server provides access to EFN's (Ekonomikanalen och Finansmagasinet)
financial news, expert analysis, and market commentary.

Designed to complement avanza-mcp (which covers quantitative market data)
by providing the qualitative/editorial layer:
- Breaking financial news and market updates
- Expert columns, commentary, and analysis
- Analyst stock recommendations
- Quarterly report commentary
- Video (Börslunch) and podcast episodes
- 80+ topic categories for filtered news
"""

__version__ = "0.1.0"

from fastmcp import FastMCP

mcp = FastMCP("EFN MCP Server")

from . import prompts  # noqa: F401, E402
from . import resources  # noqa: F401, E402
from . import tools  # noqa: F401, E402


def main() -> None:
    """Entry point for the MCP server."""
    mcp.run()
