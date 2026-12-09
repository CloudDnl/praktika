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
- Money uses Decimal. Each step is rounded half up to 2 decimals; the
  net price is calculated in one expression and rounded once at the end.
- type and client: spaces and letter case are ignored. Ids are compared
  exactly (case-sensitive, no trimming).
- A number given as text, or a true/false value, is INVALID_VALUE.
  volume must be above 0, distance and basePrice must not be negative.

## Dates
Both YYYY-MM-DD and DD/MM/YYYY are accepted. The shape is checked with
a regex first, then the date is checked to be real (leap years
included). Anything else is INVALID_DATE.

## Error priority
If a record has several problems, the first match in this order is
reported: DUPLICATE_ID, MISSING_FIELD, UNKNOWN_TYPE, UNKNOWN_CLIENT,
INVALID_DATE, INVALID_VALUE. Every id is registered as seen even if the
record is rejected, so a later record with the same id is a duplicate.
A record that is not an object, or whose id is not text, is reported as
MISSING_FIELD with an empty ShipmentID.

## Input handling
Invalid answers (not a number, below 0, nan, inf) are asked again.
If the answers run out, Task 2 is skipped and task2.csv is not written.
Task 1 files are written before the questions are asked.

## AI usage
Tool: Claude, used as a tutor and code generator.
- I wrote the discount and VAT logic, calculate_delivery() (from a
  skeleton with blanks), and the date parsing, and fixed the bugs Claude
  pointed out (wrong operator, unused VAT rate, wrong date separators).
- Claude generated: config.py (rates copied from the task PDF), the
  validation function, split_records, the CSV writers, the restructure
  of main() for Task 2, the test data and test commands, and the first
  draft of this README.
- I tested with hand-made bad records and I reviewed the code so I can
  explain it.