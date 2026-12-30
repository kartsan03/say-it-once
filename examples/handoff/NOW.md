# NOW.md

> Historical excerpt. This folder contains the original CSV and the note. The script `total.py` is omitted, so the commands below describe the earlier session.

## Goal
`total.py` prints the sum of the `price` column of `prices.csv`. Reached when `python3 -I total.py` prints a total and lists every skipped row.

Next goal (after this one): a total with 20% tax added.

## Done
- `total.py` exists in this folder, stdlib only (csv, decimal).
- Check: `python3 -I total.py` prints:
  - `skipped line 4: item='bowl' price='n/a' is not a number`
  - `rows counted: 3`, `rows skipped: 1`, `total: 1170.50`
- `prices.csv` was only read, never written.

## Decided
- No pandas: the user tried it yesterday and dropped it because it is too heavy for their old laptop. Use `csv` and `decimal`.
- `Decimal` instead of float, so money sums are exact.
- `"1,150"` is read as 1150 (comma = thousands separator), because the other prices use a dot for decimals. Not yet confirmed with the user. If they meant decimal comma, it is 1.15 and the total changes.
- Non-numeric prices are skipped and printed, not treated as 0.
- Tried: nothing else.

## User's own words
- "never change prices.csv, my accountant owns it."
- "We tried pandas yesterday and dropped it, it is too heavy for my old laptop."
- "A price that is not a number is skipped and printed."
- "The next thing I want after this is a total with 20% tax"

## Next
1. Ask the user whether `1,150` means one thousand one hundred fifty (current reading) or 1.15.
2. Add a tax line to `total.py`: total × 1.20, printed with 2 decimals. Keep the untaxed total of 1170.50 visible. The taxed total should be 1404.60.
3. Run the check command above and confirm the new output; then verify `prices.csv` is unchanged (compare with a copy made before the run).

## Waiting for
- The user: confirmation of how `1,150` should be read.
