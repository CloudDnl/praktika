# Fuel Delivery Pricing

## Requirements
Python 3.x (tested on 3.14.9). Standard library only, nothing to install.

## How to run
Put shipments.json in the folder where you start the program, then run:

    python main.py        (python3 main.py on Linux/macOS)

Answers are read from standard input, one per line: Task 2 VAT, then
Task 2 excise. Output goes to the ./output folder.

    printf "25\n0.52\n" | python main.py

## Parts done
Task 1, Task 2.
Not done: Bonus 1, Bonus 2.

## Design
- config.py: all rates, limits and the VAT change date.
- pricing.py: calculate_delivery(), a pure function (no files, no console).
- main.py: file reading, validation, prompts, CSV writing.
- Money uses Decimal, rounded half up to 2 decimals at each step.

## Dates
Both YYYY-MM-DD and DD/MM/YYYY are accepted. The shape is checked with
a regex first, then the date is checked to be real (leap years
included). Anything else is INVALID_DATE.

## Error priority
If a record has several problems, the first match in this order is
reported: DUPLICATE_ID, MISSING_FIELD, UNKNOWN_TYPE, UNKNOWN_CLIENT,
INVALID_DATE, INVALID_VALUE. Every id is registered as seen even if the
record is rejected, so a later record with the same id is a duplicate.

## Input handling
Invalid answers (not a number, below 0, nan, inf) are asked again.
If the answers run out, Task 2 is skipped and task2.csv is not written.

## AI usage
Tool: Claude. Used for: Generating config.py, generating more test data, generating skeletons of functions with blanks, small bug hunting, this README draft.