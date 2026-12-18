# Birthday Fraction

Enter a date of birth. Get the fraction.

## Method

1. Sum the digits of the month and the day, then reduce to a single digit.
2. Sum the digits of the year, then reduce to a single digit.
3. Return month-day digit over year digit.

## Usage

```bash
python birthday_fraction.py 6 28 1971
```

Prints: `7/6`

Or run with no arguments for an interactive prompt.

## Notes

- No name lookup. The user supplies the date.
- Deterministic: same input always returns the same fraction.
- Names withheld pending further review.
