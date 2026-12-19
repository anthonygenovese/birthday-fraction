"""Tests for unreduced birthday-fraction calculation and date validation."""

from __future__ import annotations

import pytest

from birthday_fraction_mcp.calculator import (
    InvalidBirthDate,
    birthday_fraction,
    digit_sum,
    format_decimal,
    is_leap_year,
    is_valid_date,
)


def test_example_unreduced_fraction_for_june_28_1971():
    result = birthday_fraction(6, 28, 1971)
    assert result.month_digit_sum == 6
    assert result.day_digit_sum == 10
    assert result.year_digit_sum == 18
    assert result.top == 16
    assert result.bottom == 18
    assert result.fraction == "16/18"
    assert result.decimal == pytest.approx(16 / 18)
    assert result.display.startswith("16/18")


def test_digits_are_not_reduced_before_summing():
    # 09/21/1986 -> 9 + 2 + 1 = 12 over 1+9+8+6 = 24. Unreduced, not 1/2.
    result = birthday_fraction(9, 21, 1986)
    assert result.top == 12
    assert result.bottom == 24
    assert result.fraction == "12/24"
    assert result.decimal == pytest.approx(0.5)


def test_fraction_stays_unreduced_when_reducible():
    result = birthday_fraction(1, 1, 1971)
    assert result.fraction == "2/18"
    assert result.top == 2
    assert result.bottom == 18


def test_leading_zeros_do_not_change_digit_sums():
    padded = birthday_fraction(6, 8, 1971)
    assert padded.month_digit_sum == digit_sum(6)
    assert padded.day_digit_sum == digit_sum(8)
    assert padded.fraction == "14/18"


def test_year_2000_and_later_are_calculated():
    result = birthday_fraction(1, 1, 2000)
    assert result.fraction == "2/2"
    assert result.decimal == pytest.approx(1.0)


@pytest.mark.parametrize(
    ("month", "day", "year"),
    [
        (0, 1, 1971),
        (13, 1, 1971),
        (1, 0, 1971),
        (1, 32, 1971),
        (4, 31, 1971),
        (2, 29, 1971),
        (2, 29, 1900),
        (2, 30, 2000),
        (6, 28, 0),
        (6, 28, -1),
    ],
)
def test_invalid_calendar_dates_are_rejected(month, day, year):
    assert is_valid_date(month, day, year) is False
    with pytest.raises(InvalidBirthDate):
        birthday_fraction(month, day, year)


def test_leap_day_2000_is_valid():
    assert is_leap_year(2000) is True
    assert is_valid_date(2, 29, 2000) is True
    result = birthday_fraction(2, 29, 2000)
    # 2 + 2+9 = 13, year 2+0+0+0 = 2
    assert result.fraction == "13/2"


def test_leap_day_1904_is_valid():
    assert is_leap_year(1900) is False
    assert is_leap_year(1904) is True
    result = birthday_fraction(2, 29, 1904)
    assert result.fraction == "13/14"


def test_format_decimal_terminating_and_repeating():
    assert format_decimal(12, 24) == "0.5"
    assert format_decimal(16, 16) == "1"
    assert format_decimal(16, 18) == "0.888889"
    assert format_decimal(2, 18) == "0.111111"
