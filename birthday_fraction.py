#!/usr/bin/env python3
"""Birthday Fraction — date in, fraction out."""
import sys


def digit_sum(n):
    return sum(int(d) for d in str(n))


def reduce_digit(n):
    while n > 9:
        n = digit_sum(n)
    return n


def birthday_fraction(month, day, year):
    top = reduce_digit(digit_sum(month) + digit_sum(day))
    bottom = reduce_digit(digit_sum(year))
    return f"{top}/{bottom}"


def main():
    if len(sys.argv) == 4:
        month, day, year = map(int, sys.argv[1:4])
    else:
        raw = input("Date of birth (MM DD YYYY): ").split()
        month, day, year = map(int, raw)
    print(birthday_fraction(month, day, year))


if __name__ == "__main__":
    main()
