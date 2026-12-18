#!/usr/bin/env python3
"""Tests for enumerations.py."""

import json
import unittest
from io import StringIO
from unittest.mock import patch

import enumerations as enum


class DigitAndCalendarTests(unittest.TestCase):
    def test_example_unreduced_sums(self):
        top, bottom = enum.unreduced_digit_sums(9, 21, 1986)
        self.assertEqual((top, bottom), (12, 24))
        self.assertEqual(enum.reduced_fraction_for_date(9, 21, 1986), "1/2")

    def test_year_is_four_digit(self):
        self.assertEqual(enum.year_digit_sum(1900), 10)
        self.assertEqual(enum.year_digit_sum(1999), 28)

    def test_1900_is_not_a_leap_year(self):
        self.assertFalse(enum.is_leap_year(1900))
        self.assertFalse(enum.is_valid_date(2, 29, 1900))
        self.assertTrue(enum.is_leap_year(1904))
        self.assertTrue(enum.is_valid_date(2, 29, 1904))
        self.assertTrue(enum.is_leap_year(1996))
        self.assertFalse(enum.is_leap_year(1999))

    def test_reduce_with_gcd(self):
        self.assertEqual(enum.reduce_fraction(12, 24), (1, 2))
        self.assertEqual(enum.reduce_fraction(20, 10), (2, 1))
        self.assertEqual(enum.reduce_fraction(2, 28), (1, 14))


class EnumerationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = enum.enumerate_fractions()

    def test_birthday_count(self):
        dates = list(enum.iter_valid_birthdays())
        self.assertEqual(len(dates), 36524)
        self.assertEqual(self.result.total_birthdays, 36524)
        self.assertEqual(dates[0], (1, 1, 1900))
        self.assertEqual(dates[-1], (12, 31, 1999))
        self.assertNotIn((2, 29, 1900), dates)
        self.assertIn((2, 29, 1904), dates)

    def test_distinct_fraction_range_and_mode(self):
        by_value = self.result.sorted_by_value()
        self.assertEqual(self.result.distinct_count, 261)
        self.assertEqual(by_value[0].fraction, "1/14")
        self.assertEqual(by_value[-1].fraction, "2/1")
        most = self.result.most_common(1)[0]
        self.assertEqual(most.fraction, "1/2")
        self.assertEqual(most.count, 1584)

    def test_only_single_birthday_fraction(self):
        unique = self.result.unique_fractions()
        self.assertEqual(len(unique), 1)
        self.assertEqual(unique[0].fraction, "2/1")
        self.assertEqual(unique[0].dates, ("09/29/1900",))
        self.assertEqual(enum.unreduced_digit_sums(9, 29, 1900), (20, 10))

    def test_counts_sum_to_total(self):
        self.assertEqual(sum(self.result.counts.values()), 36524)
        self.assertEqual(len(self.result.counts), 261)


class CliTests(unittest.TestCase):
    def test_text_summary_includes_headline_figures(self):
        buf = StringIO()
        with patch("sys.stdout", buf):
            code = enum.main([])
        self.assertEqual(code, 0)
        text = buf.getvalue()
        self.assertIn("36,524", text)
        self.assertIn("261", text)
        self.assertIn("1/2", text)
        self.assertIn("1,584", text)
        self.assertIn("2/1", text)
        self.assertIn("09/29/1900", text)
        self.assertIn("1/14", text)

    def test_json_flag(self):
        buf = StringIO()
        with patch("sys.stdout", buf):
            code = enum.main(["--json"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["total_birthdays"], 36524)
        self.assertEqual(payload["distinct_reduced_fractions"], 261)
        self.assertEqual(payload["range"], {"min": "1/14", "max": "2/1"})
        self.assertEqual(payload["most_common"][0]["fraction"], "1/2")
        self.assertEqual(payload["most_common"][0]["count"], 1584)
        self.assertEqual(
            payload["unique_fractions"],
            [{"fraction": "2/1", "count": 1, "dates": ["09/29/1900"]}],
        )


if __name__ == "__main__":
    unittest.main()
