"""MCP server "interview-guides": serves the markdown guides in resources/.

Tools:
    list_guides()   -> the guide names (the .md files in resources/, without ".md")
    get_guide(name) -> the full markdown of one guide

Run it (it prints a banner, then waits for an MCP client on stdio):
    python mcp/server.py
"""
from __future__ import annotations

from pathlib import Path

from fastmcp import FastMCP

# This file is mcp/server.py, so the project root is one level up.
RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"

mcp = FastMCP("interview-guides")


def guide_names() -> list[str]:
    """Names of the available guides, sorted, e.g. 'decomposition-guide'."""
    return sorted(path.stem for path in RESOURCES_DIR.glob("*.md"))


@mcp.tool
def list_guides() -> list[str]:
    """List the available interview-prep guides by name."""
    return guide_names()


@mcp.tool
def get_guide(name: str) -> str:
    """Return the full markdown of one guide. Use a name from list_guides()."""
    stem = name.removesuffix(".md")
    available = guide_names()
    # Only names from the list are accepted, so a path like "../.env" can't be read.
    if stem not in available:
        raise ValueError(f"No guide named '{name}'. Available guides: {', '.join(available)}")
    return (RESOURCES_DIR / f"{stem}.md").read_text(encoding="utf-8")


if __name__ == "__main__":
    mcp.run()
