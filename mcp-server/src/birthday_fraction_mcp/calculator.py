"""Unreduced birthday-fraction calculation.

Sum the individual digits of month, day, and year with no pre-reducing:

    top = month_digit_sum + day_digit_sum
    bottom = year_digit_sum

The fraction is left unreduced. The decimal is ``top / bottom``.
"""

from __future__ import annotations

from dataclasses import dataclass

# Index 0 is unused so month numbers map directly.
_MONTH_LENGTHS = (0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


class InvalidBirthDate(ValueError):
    """Raised when month/day/year is not a real calendar date."""


@dataclass(frozen=True)
class BirthdayFraction:
    """Unreduced digit-sum fraction for one valid birth date."""

    month: int
    day: int
    year: int
    month_digit_sum: int
    day_digit_sum: int
    year_digit_sum: int
    top: int
    bottom: int
    fraction: str
    decimal: float
    decimal_display: str
    display: str

    def as_dict(self) -> dict[str, int | float | str]:
        return {
            "month": self.month,
            "day": self.day,
            "year": self.year,
            "month_digit_sum": self.month_digit_sum,
            "day_digit_sum": self.day_digit_sum,
            "year_digit_sum": self.year_digit_sum,
            "top": self.top,
            "bottom": self.bottom,
            "fraction": self.fraction,
            "decimal": self.decimal,
            "decimal_display": self.decimal_display,
            "display": self.display,
        }


def digit_sum(n: int) -> int:
    """Sum the decimal digits of a non-negative integer. Digits are not reduced."""
    if n < 0:
        raise ValueError(f"digit_sum expects a non-negative integer, got {n}")
    return sum(int(ch) for ch in str(n))


def is_leap_year(year: int) -> bool:
    """Return True if ``year`` is a Gregorian leap year."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(month: int, year: int) -> int:
    """Return the number of days in ``month`` of ``year``."""
    if month < 1 or month > 12:
        raise InvalidBirthDate(f"month must be in 1..12, got {month}")
    if month == 2 and is_leap_year(year):
        return 29
    return _MONTH_LENGTHS[month]


def is_valid_date(month: int, day: int, year: int) -> bool:
    """Return True if ``month/day/year`` is a real Gregorian calendar date."""
    if not isinstance(month, int) or not isinstance(day, int) or not isinstance(year, int):
        return False
    if isinstance(month, bool) or isinstance(day, bool) or isinstance(year, bool):
        return False
    if year < 1 or month < 1 or month > 12 or day < 1:
        return False
    return day <= days_in_month(month, year)


def format_date(month: int, day: int, year: int) -> str:
    """Format a date as MM/DD/YYYY."""
    return f"{month:02d}/{day:02d}/{year:04d}"


def format_decimal(top: int, bottom: int) -> str:
    """Format ``top / bottom`` for display.

    Terminating decimals are exact. Repeating decimals use six places with
    trailing zeros stripped, matching the browser calculator.
    """
    if bottom == 0:
        raise ZeroDivisionError("cannot format a decimal with denominator 0")

    def gcd(a: int, b: int) -> int:
        while b:
            a, b = b, a % b
        return a

    divisor = gcd(top, bottom)
    reduced_den = bottom // divisor
    twos = 0
    fives = 0
    while reduced_den % 2 == 0:
        reduced_den //= 2
        twos += 1
    while reduced_den % 5 == 0:
        reduced_den //= 5
        fives += 1
    if reduced_den == 1:
        places = max(twos, fives)
        numerator = top // divisor
        for _ in range(twos, places):
            numerator *= 2
        for _ in range(fives, places):
            numerator *= 5
        if places == 0:
            return str(numerator)
        text = str(numerator).zfill(places + 1)
        whole = text[:-places] or "0"
        frac = text[-places:].rstrip("0")
        return whole + (("." + frac) if frac else "")
    rendered = f"{top / bottom:.6f}".rstrip("0").rstrip(".")
    return rendered


def birthday_fraction(month: int, day: int, year: int) -> BirthdayFraction:
    """Return the unreduced digit-sum fraction for a valid calendar date.

    Example: 06/28/1971 -> month digits 6, day digits 2+8=10, year digits
    1+9+7+1=18, so the fraction is ``16/18`` and the decimal is ``16/18``.
    """
    if not is_valid_date(month, day, year):
        raise InvalidBirthDate(
            f"invalid calendar date: {month}/{day}/{year}. "
            "Provide a real Gregorian date with month 1-12, a valid day, and year >= 1."
        )

    month_digits = digit_sum(month)
    day_digits = digit_sum(day)
    year_digits = digit_sum(year)
    top = month_digits + day_digits
    bottom = year_digits
    if bottom == 0:
        raise InvalidBirthDate(
            f"year digit sum is 0 for {format_date(month, day, year)}; cannot form a fraction"
        )

    fraction = f"{top}/{bottom}"
    decimal = top / bottom
    decimal_display = format_decimal(top, bottom)
    display = f"{fraction} = {decimal_display}"
    return BirthdayFraction(
        month=month,
        day=day,
        year=year,
        month_digit_sum=month_digits,
        day_digit_sum=day_digits,
        year_digit_sum=year_digits,
        top=top,
        bottom=bottom,
        fraction=fraction,
        decimal=decimal,
        decimal_display=decimal_display,
        display=display,
    )
