# 5. Python concepts used

## Values and collections

Strings represent IDs, dates and CSV fields; integers represent quantities/counts; `Decimal` represents money; `date` represents dates. `Store.products`, `suppliers`, and `customers` are dictionaries keyed by ID for fast lookup. Transactions and movements are lists of dictionaries. Purchase/sale input lines are tuples such as `("A1", 2, "1.00")`. Sets deduplicate product IDs in supplier analytics. `defaultdict` initializes analytics accumulators.

## Conditions, loops and functions

`run()` uses `while True`, `if`/`elif` menu dispatch and loops for multi-line billing. Methods use `for` to validate and aggregate. `return` sends calculated values to the menu or next operation; `raise ValueError` signals invalid domain input. Functions accept named parameters like `period` and optional parameters such as `customer_id=None`.

## Comprehensions and lambdas

Dictionary comprehensions load master records keyed by ID: `{x["id"]: x for x in ...}`. List comprehensions create filtered results. Generator expressions feed `sum()`. A lambda is used in `sorted(..., key=lambda r: r["purchase_value"], reverse=True)` to define a sort key inline. This is a small functional-style use; the project does not use a functional programming framework.

## OOP

`Storage` and `Store` are classes; `Storage(...)` and `Store(storage)` create objects. Methods group state and related operations. Store encapsulates an in-memory state interface, though its collections are public and can be edited directly; encapsulation is therefore partial, not strict. Inheritance and polymorphism are not used.

## Files, CSV and JSON

`Path.open()` / `open()` handle files with context managers (`with`) so files close automatically. `csv.DictReader` and `DictWriter` map rows to/from dictionaries. `json.load` parses transaction files; `json.dump(..., indent=2)` saves readable data.

## Decimal and dates

`Decimal(str(value))` avoids common binary floating-point representation errors for money. `quantize(Decimal("0.01"))` rounds to cents. `date.today()`, `date.fromisoformat()`, `timedelta`, and `isocalendar()` support expiry and daily/weekly/monthly grouping.

## Exceptions and imports

`try/except` handles missing/corrupt files and user-operation errors. `ValueError` represents business validation failures. Imports share code between modules and avoid putting storage logic in the terminal file. `config.py` centralizes rules.

## Testing

`unittest.TestCase` provides test methods whose names begin `test_`, assertions such as `assertEqual`, and setup/teardown hooks. `TemporaryDirectory` isolates files. Running unittest discovery finds and executes tests.

## Concepts not used

There is no database, GUI, async code, inheritance hierarchy, decorators, type annotations, custom iterator, lambda-heavy pipeline, or third-party framework. Explain these as absent if asked rather than claiming them.
