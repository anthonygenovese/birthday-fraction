# Birthday Fraction MCP Server

MCP server for the birthday-fraction calculator. It exposes one tool that takes a birth date (`month`, `day`, `year`), checks that the date is a real calendar date, and returns the **unreduced** digit-sum fraction plus its decimal.

This directory is self-contained. It does not import or modify the repository root files.

## Method

Digits are summed individually. Nothing is reduced to a single digit first, and the resulting fraction is left unreduced.

1. `month_digit_sum` = sum of the digits of `month`
2. `day_digit_sum` = sum of the digits of `day`
3. `year_digit_sum` = sum of the digits of `year`
4. `top` = `month_digit_sum` + `day_digit_sum`
5. `bottom` = `year_digit_sum`
6. Fraction string: `top/bottom` (unreduced)
7. Decimal: `top / bottom`

Example: `06/28/1971`

- month digits: `6` → `6`
- day digits: `2 + 8` → `10`
- year digits: `1 + 9 + 7 + 1` → `18`
- fraction: `16/18`
- decimal: `16/18` (`0.888889` when displayed to six places)

## Requirements

- Python 3.11 or newer
- An MCP host such as Cursor, Claude Desktop, or VS Code

## Installation

From the repository root:

```bash
cd mcp-server
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

That installs the `birthday-fraction-mcp` console script and the `birthday_fraction_mcp` package.

## Run the server

The server speaks MCP over stdio. A host launches it as a subprocess; running it yourself waits on stdin.

```bash
# after activating the virtualenv
birthday-fraction-mcp

# or
python -m birthday_fraction_mcp

# or, from mcp-server/ with the package installed
python server.py
```

Inspect it with the MCP Inspector (needs Node.js / `npx`):

```bash
mcp dev server.py
```

## Tool: `calculate_birthday_fraction`

| Argument | Type | Meaning |
| --- | --- | --- |
| `month` | integer | Birth month, 1–12 |
| `day` | integer | Birth day of month |
| `year` | integer | Birth year, `>= 1` |

The tool rejects dates that are not real Gregorian calendar dates (for example `02/29/1971` or `04/31/2001`).

Successful result fields:

| Field | Meaning |
| --- | --- |
| `fraction` | Unreduced fraction string, e.g. `"16/18"` |
| `decimal` | Numeric value of `top / bottom` |
| `decimal_display` | Display form of the decimal |
| `display` | Fraction and decimal together, e.g. `"16/18 = 0.888889"` |
| `top`, `bottom` | Unreduced numerator and denominator |
| `month_digit_sum`, `day_digit_sum`, `year_digit_sum` | Per-part digit sums |

## Client configuration

Replace `/absolute/path/to/birthday-fraction` with the clone path on your machine. Prefer the virtualenv interpreter so the host uses the installed package.

### Cursor

Create or edit `.cursor/mcp.json` in the project, or add the server in Cursor Settings → MCP:

```json
{
  "mcpServers": {
    "birthday-fraction": {
      "command": "/absolute/path/to/birthday-fraction/mcp-server/.venv/bin/python",
      "args": ["-m", "birthday_fraction_mcp"]
    }
  }
}
```

On Windows use `.venv\\Scripts\\python.exe`.

### Claude Desktop

Edit the Claude Desktop config file:

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "birthday-fraction": {
      "command": "/absolute/path/to/birthday-fraction/mcp-server/.venv/bin/python",
      "args": ["-m", "birthday_fraction_mcp"]
    }
  }
}
```

Restart Claude Desktop after saving.

### VS Code / GitHub Copilot

Add to your MCP configuration (`mcp.json`):

```json
{
  "servers": {
    "birthday-fraction": {
      "type": "stdio",
      "command": "/absolute/path/to/birthday-fraction/mcp-server/.venv/bin/python",
      "args": ["-m", "birthday_fraction_mcp"]
    }
  }
}
```

### Generic stdio host

Any MCP client that can spawn a local process can use:

- **command:** `/absolute/path/to/birthday-fraction/mcp-server/.venv/bin/python`
- **args:** `["-m", "birthday_fraction_mcp"]`
- **transport:** stdio

If the package is installed into that interpreter, no extra `PYTHONPATH` or working directory is required.

## Tests

From `mcp-server/` with the virtualenv active:

```bash
pip install -e ".[dev]"
pytest
```

The suite covers:

- the `06/28/1971` → `16/18` example
- unreduced fractions (no gcd reduction)
- calendar validation, including leap years
- MCP tool listing, successful calls, structured output, and invalid-date errors

## Layout

```
mcp-server/
  README.md
  pyproject.toml
  requirements.txt
  requirements-dev.txt
  server.py
  src/birthday_fraction_mcp/
    calculator.py
    server.py
  tests/
    test_calculator.py
    test_mcp_tool.py
```
