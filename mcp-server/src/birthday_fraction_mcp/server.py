"""MCP server exposing the birthday-fraction calculator."""

from __future__ import annotations

from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

from birthday_fraction_mcp.calculator import InvalidBirthDate, birthday_fraction

mcp = MCPServer(
    "birthday-fraction",
    instructions=(
        "Call calculate_birthday_fraction with a birth date as month, day, and year. "
        "The tool validates that the date is a real calendar date, then returns the "
        "unreduced digit-sum fraction and its decimal. Digits are summed with no "
        "pre-reducing: top = month digit sum + day digit sum, bottom = year digit sum."
    ),
)


class BirthdayFractionResult(BaseModel):
    """Unreduced birthday fraction and its decimal."""

    month: int = Field(description="Birth month, 1-12.")
    day: int = Field(description="Birth day of month.")
    year: int = Field(description="Birth year.")
    month_digit_sum: int = Field(description="Sum of the individual digits of month.")
    day_digit_sum: int = Field(description="Sum of the individual digits of day.")
    year_digit_sum: int = Field(description="Sum of the individual digits of year.")
    top: int = Field(description="month_digit_sum + day_digit_sum.")
    bottom: int = Field(description="year_digit_sum.")
    fraction: str = Field(description="Unreduced fraction string, e.g. 16/18.")
    decimal: float = Field(description="Decimal value of top / bottom.")
    decimal_display: str = Field(description="Human-readable decimal of top / bottom.")
    display: str = Field(description="Fraction and decimal together, e.g. 16/18 = 0.888889.")


@mcp.tool(
    title="Calculate birthday fraction",
    annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False),
)
def calculate_birthday_fraction(
    month: Annotated[int, Field(description="Birth month as an integer from 1 to 12.", ge=1, le=12)],
    day: Annotated[int, Field(description="Birth day of month as an integer.", ge=1, le=31)],
    year: Annotated[int, Field(description="Birth year as an integer, year >= 1.", ge=1)],
) -> BirthdayFractionResult:
    """Return the unreduced birthday fraction and decimal for a birth date.

    Sums the individual digits of month, day, and year with no pre-reducing.
    top = month_digit_sum + day_digit_sum. bottom = year_digit_sum.
    The fraction is left unreduced. Example: 06/28/1971 -> 16/18.
    """
    try:
        result = birthday_fraction(month, day, year)
    except InvalidBirthDate as exc:
        raise ToolError(str(exc)) from exc
    return BirthdayFractionResult(**result.as_dict())


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
