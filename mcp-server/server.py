"""Convenience entry point for `mcp run server.py` and MCP hosts."""

from birthday_fraction_mcp.server import main, mcp

__all__ = ["main", "mcp"]

if __name__ == "__main__":
    main()
