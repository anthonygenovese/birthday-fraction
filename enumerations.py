#!/usr/bin/env python3
"""Enumerate reduced birthday fractions for every valid date from 1900 through 1999.

For each calendar date, the numerator is the sum of the individual digits of the
month plus the sum of the individual digits of the day. The denominator is the
sum of the individual digits of the four-digit year. Digits are not reduced
before summing. The resulting fraction is then reduced to lowest terms.

Example: 09/21/1986 -> top = 9 + 2 + 1 = 12, bottom = 1 + 9 + 8 + 6 = 24,
which reduces to 1/2.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable, Iterator, Sequence

START_YEAR = 1900
END_YEAR = 1999
EXPECTED_BIRTHDAY_COUNT = 36524
DEFAULT_TOP_N = 10

# Index 0 is unused so month numbers map directly.
_MONTH_LENGTHS = (0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def digit_sum(n: int) -> int:
    """Return the sum of the decimal digits of a non-negative integer.

    Digits are not reduced to a single digit. Leading zeros are not present in
    the decimal representation, which does not change the sum.
    """
    if n < 0:
        raise ValueError(f"digit_sum expects a non-negative integer, got {n}")
    return sum(int(ch) for ch in str(n))


def year_digit_sum(year: int) -> int:
    """Return the sum of the four digits of ``year`` (zero-padded if needed)."""
    if year < 0:
        raise ValueError(f"year_digit_sum expects a non-negative year, got {year}")
    return sum(int(ch) for ch in f"{year:04d}")


def is_leap_year(year: int) -> bool:
    """Return True if ``year`` is a Gregorian leap year.

    1900 is not a leap year: it is divisible by 100 but not by 400.
    """
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(month: int, year: int) -> int:
    """Return the number of days in ``month`` of ``year``."""
    if month < 1 or month > 12:
        raise ValueError(f"month must be in 1..12, got {month}")
    if month == 2 and is_leap_year(year):
        return 29
    return _MONTH_LENGTHS[month]


def is_valid_date(month: int, day: int, year: int) -> bool:
    """Return True if ``month/day/year`` is a real calendar date."""
    if month < 1 or month > 12 or day < 1:
        return False
    return day <= days_in_month(month, year)


def format_date(month: int, day: int, year: int) -> str:
    """Format a date as MM/DD/YYYY."""
    return f"{month:02d}/{day:02d}/{year:04d}"


def iter_valid_birthdays(
    start_year: int = START_YEAR,
    end_year: int = END_YEAR,
) -> Iterator[tuple[int, int, int]]:
    """Yield every valid ``(month, day, year)`` from Jan 1 of ``start_year``
    through Dec 31 of ``end_year``, inclusive.
    """
    if start_year > end_year:
        raise ValueError("start_year must be <= end_year")
    for year in range(start_year, end_year + 1):
        for month in range(1, 13):
            for day in range(1, days_in_month(month, year) + 1):
                yield month, day, year


def unreduced_digit_sums(month: int, day: int, year: int) -> tuple[int, int]:
    """Return ``(top, bottom)`` digit sums with no pre-reduction.

    ``top`` is the month digit sum plus the day digit sum.
    ``bottom`` is the four-digit year digit sum.
    """
    if not is_valid_date(month, day, year):
        raise ValueError(f"invalid calendar date: {format_date(month, day, year)}")
    top = digit_sum(month) + digit_sum(day)
    bottom = year_digit_sum(year)
    return top, bottom


def reduce_fraction(numerator: int, denominator: int) -> tuple[int, int]:
    """Reduce ``numerator/denominator`` to lowest terms using ``math.gcd``."""
    if denominator == 0:
        raise ZeroDivisionError("cannot reduce a fraction with denominator 0")
    if numerator == 0:
        return 0, 1
    sign = -1 if (numerator < 0) ^ (denominator < 0) else 1
    numerator, denominator = abs(numerator), abs(denominator)
    divisor = math.gcd(numerator, denominator)
    return sign * (numerator // divisor), denominator // divisor


def fraction_string(numerator: int, denominator: int) -> str:
    """Format a fraction as ``"numerator/denominator"``."""
    return f"{numerator}/{denominator}"


def reduced_fraction_for_date(month: int, day: int, year: int) -> str:
    """Return the reduced birthday fraction for a valid calendar date."""
    top, bottom = unreduced_digit_sums(month, day, year)
    num, den = reduce_fraction(top, bottom)
    return fraction_string(num, den)


def fraction_value(fraction: str) -> float:
    """Return the numeric value of a ``"n/d"`` fraction string."""
    numerator, denominator = fraction.split("/", 1)
    return int(numerator) / int(denominator)


@dataclass(frozen=True)
class FractionTally:
    """One distinct reduced fraction and the birthdays that map to it."""

    fraction: str
    numerator: int
    denominator: int
    count: int
    dates: tuple[str, ...]

    @property
    def value(self) -> float:
        return self.numerator / self.denominator

    def percentage(self, total: int) -> float:
        if total <= 0:
            return 0.0
        return 100.0 * self.count / total


@dataclass(frozen=True)
class EnumerationResult:
    """Full enumeration of reduced birthday fractions over a date range."""

    start_year: int
    end_year: int
    total_birthdays: int
    tallies: tuple[FractionTally, ...]

    @property
    def distinct_count(self) -> int:
        return len(self.tallies)

    @property
    def counts(self) -> dict[str, int]:
        return {tally.fraction: tally.count for tally in self.tallies}

    def sorted_by_value(self) -> tuple[FractionTally, ...]:
        return tuple(sorted(self.tallies, key=lambda t: (t.value, t.numerator, t.denominator)))

    def sorted_by_count(self) -> tuple[FractionTally, ...]:
        return tuple(
            sorted(
                self.tallies,
                key=lambda t: (-t.count, t.value, t.numerator, t.denominator),
            )
        )

    def most_common(self, n: int = DEFAULT_TOP_N) -> tuple[FractionTally, ...]:
        return self.sorted_by_count()[: max(n, 0)]

    def unique_fractions(self) -> tuple[FractionTally, ...]:
        return tuple(tally for tally in self.sorted_by_value() if tally.count == 1)

    def to_json_dict(self, top_n: int = DEFAULT_TOP_N) -> dict:
        by_value = self.sorted_by_value()
        return {
            "start": format_date(1, 1, self.start_year),
            "end": format_date(12, 31, self.end_year),
            "total_birthdays": self.total_birthdays,
            "distinct_reduced_fractions": self.distinct_count,
            "range": {
                "min": by_value[0].fraction if by_value else None,
                "max": by_value[-1].fraction if by_value else None,
            },
            "most_common": [
                {
                    "fraction": tally.fraction,
                    "count": tally.count,
                    "percentage": round(tally.percentage(self.total_birthdays), 4),
                }
                for tally in self.most_common(top_n)
            ],
            "unique_fractions": [
                {
                    "fraction": tally.fraction,
                    "count": tally.count,
                    "dates": list(tally.dates),
                }
                for tally in self.unique_fractions()
            ],
            "fractions": [
                {
                    "fraction": tally.fraction,
                    "count": tally.count,
                    "percentage": round(tally.percentage(self.total_birthdays), 4),
                }
                for tally in by_value
            ],
        }


def enumerate_fractions(
    start_year: int = START_YEAR,
    end_year: int = END_YEAR,
    birthdays: Iterable[tuple[int, int, int]] | None = None,
) -> EnumerationResult:
    """Enumerate reduced fractions for every valid birthday in the range.

    ``birthdays`` may be supplied to enumerate a custom sequence of dates;
    otherwise every valid date from ``start_year`` through ``end_year`` is used.
    """
    dates_by_fraction: dict[str, list[str]] = defaultdict(list)
    parts: dict[str, tuple[int, int]] = {}
    total = 0

    sequence = (
        birthdays
        if birthdays is not None
        else iter_valid_birthdays(start_year, end_year)
    )
    for month, day, year in sequence:
        top, bottom = unreduced_digit_sums(month, day, year)
        numerator, denominator = reduce_fraction(top, bottom)
        key = fraction_string(numerator, denominator)
        dates_by_fraction[key].append(format_date(month, day, year))
        parts[key] = (numerator, denominator)
        total += 1

    tallies = tuple(
        FractionTally(
            fraction=key,
            numerator=parts[key][0],
            denominator=parts[key][1],
            count=len(dates),
            dates=tuple(dates),
        )
        for key, dates in dates_by_fraction.items()
    )
    return EnumerationResult(
        start_year=start_year,
        end_year=end_year,
        total_birthdays=total,
        tallies=tallies,
    )


def _format_int(n: int) -> str:
    return f"{n:,}"


def format_summary(result: EnumerationResult, top_n: int = DEFAULT_TOP_N) -> str:
    """Return a human-readable summary of an enumeration."""
    by_value = result.sorted_by_value()
    lines: list[str] = [
        (
            f"Birthday fraction enumeration "
            f"({format_date(1, 1, result.start_year)} through "
            f"{format_date(12, 31, result.end_year)})"
        ),
        "=" * 60,
        f"Valid birthdays:            {_format_int(result.total_birthdays)}",
        f"Distinct reduced fractions: {_format_int(result.distinct_count)}",
    ]
    if by_value:
        lines.append(
            f"Range:                      {by_value[0].fraction}  to  {by_value[-1].fraction}"
        )

    lines.extend(["", f"Most common fractions (top {top_n})", "-" * 60])
    lines.append(f"{'fraction':<12}{'count':>10}{'percent':>12}")
    for tally in result.most_common(top_n):
        pct = tally.percentage(result.total_birthdays)
        lines.append(f"{tally.fraction:<12}{_format_int(tally.count):>10}{pct:>11.2f}%")

    unique = result.unique_fractions()
    lines.extend(["", "Fractions occurring for only one birthday", "-" * 60])
    if not unique:
        lines.append("  (none)")
    else:
        for tally in unique:
            date_list = ", ".join(tally.dates)
            lines.append(f"  {tally.fraction:<10} {date_list}")

    lines.extend(
        [
            "",
            "All distinct reduced fractions (sorted by value)",
            "-" * 60,
            f"{'fraction':<12}{'count':>10}{'percent':>12}",
        ]
    )
    for tally in by_value:
        pct = tally.percentage(result.total_birthdays)
        lines.append(f"{tally.fraction:<12}{_format_int(tally.count):>10}{pct:>11.2f}%")

    return "\n".join(lines) + "\n"


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Enumerate reduced birthday fractions for every valid date "
            f"from 01/01/{START_YEAR} through 12/31/{END_YEAR}."
        )
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print the summary as JSON instead of text",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=DEFAULT_TOP_N,
        metavar="N",
        help=f"how many most-common fractions to show (default: {DEFAULT_TOP_N})",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.top < 0:
        print("error: --top must be >= 0", file=sys.stderr)
        return 2

    result = enumerate_fractions()
    if args.json:
        json.dump(result.to_json_dict(top_n=args.top), sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(format_summary(result, top_n=args.top))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
