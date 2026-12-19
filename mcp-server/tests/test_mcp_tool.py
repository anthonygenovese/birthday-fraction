"""MCP tool behavior tests using an in-memory client."""

from __future__ import annotations

import pytest
from mcp import Client

from birthday_fraction_mcp.server import mcp


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    async with Client(mcp, raise_exceptions=True) as connected:
        yield connected


@pytest.mark.anyio
async def test_lists_calculate_birthday_fraction_tool(client: Client):
    listed = await client.list_tools()
    names = [tool.name for tool in listed.tools]
    assert "calculate_birthday_fraction" in names
    tool = next(item for item in listed.tools if item.name == "calculate_birthday_fraction")
    schema = tool.input_schema
    assert set(schema["required"]) == {"month", "day", "year"}
    assert schema["properties"]["month"]["type"] == "integer"
    assert schema["properties"]["day"]["type"] == "integer"
    assert schema["properties"]["year"]["type"] == "integer"


@pytest.mark.anyio
async def test_tool_returns_unreduced_fraction_and_decimal(client: Client):
    result = await client.call_tool(
        "calculate_birthday_fraction",
        {"month": 6, "day": 28, "year": 1971},
    )
    assert result.is_error is False
    payload = result.structured_content
    assert payload is not None
    assert payload["fraction"] == "16/18"
    assert payload["top"] == 16
    assert payload["bottom"] == 18
    assert payload["decimal"] == pytest.approx(16 / 18)
    assert payload["month_digit_sum"] == 6
    assert payload["day_digit_sum"] == 10
    assert payload["year_digit_sum"] == 18
    text = result.content[0].text
    assert "16/18" in text


@pytest.mark.anyio
async def test_tool_keeps_fraction_unreduced(client: Client):
    result = await client.call_tool(
        "calculate_birthday_fraction",
        {"month": 9, "day": 21, "year": 1986},
    )
    assert result.is_error is False
    payload = result.structured_content
    assert payload["fraction"] == "12/24"
    assert payload["decimal"] == pytest.approx(0.5)


@pytest.mark.anyio
async def test_tool_rejects_invalid_calendar_date(client: Client):
    result = await client.call_tool(
        "calculate_birthday_fraction",
        {"month": 2, "day": 29, "year": 1971},
    )
    assert result.is_error is True
    assert result.structured_content is None
    message = result.content[0].text.lower()
    assert "invalid calendar date" in message


@pytest.mark.anyio
async def test_tool_rejects_out_of_range_month_via_schema(client: Client):
    result = await client.call_tool(
        "calculate_birthday_fraction",
        {"month": 13, "day": 1, "year": 1971},
    )
    assert result.is_error is True
