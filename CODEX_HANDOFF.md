# GreenBasket Codex Handoff

## Project overview

GreenBasket is a Python standard-library terminal application for grocery inventory, purchasing, sales, and analytics. It has no third-party runtime dependencies.

## Architecture and layout

- `main.py` provides the interactive menus, sample-data initialization, and report entry points.
- `services.py` implements store records, validation, purchases, billing, returns, inventory calculations, analytics, and CSV exports.
- `storage.py` persists product, supplier, and customer records as CSV and transaction history as JSON.
- `config.py` defines tax, membership discounts, expiry warning days, and the data directory.
- `data/` contains demo product, supplier, and customer data plus empty transaction-history files. The sample names and contact numbers are fictional.
- `tests/test_greenbasket.py` contains `unittest` coverage.
- `documentation/` contains project, code, workflow, business logic, storage, testing, improvement, viva, and revision notes.
- `reports/exports/` is created by the application for local timestamped CSV reports and is ignored by Git.

## Implemented features

- Add, list, search, update, and delete products, suppliers, and customers, with dependency checks on deletion.
- Record supplier purchases and update stock with movement history.
- Create bills with membership discounts and tax; cancel bills and process approved returns.
- Track low stock, expiry warnings, inventory value, purchase expenditure, estimated gross margin, and daily, weekly, and monthly sales analytics.
- Export product, supplier, customer, low-stock, near-expiry, category, and monthly-sales reports.
- Persist data locally in CSV and JSON files.

## Pending work and known limitations

See `documentation/09_improvements.md` for the detailed review and proposed improvements. The highest priority issue is that duplicate product lines in one sale can pass stock validation individually and collectively oversell stock. Updates also bypass most input validation. Other known limitations include returned units in category/customer analytics, full-line-only returns, estimated latest-purchase-cost COGS rather than FIFO, multi-file writes without atomicity, and limited transaction-level report variants.

These are documented follow-up items; they were not changed as part of this transfer.

## Testing status

Tests use Python's built-in `unittest` and temporary directories. The test suite is present in `tests/test_greenbasket.py`. It has not been run during this transfer. To run it from the project root:

```powershell
python -m unittest discover -s tests -v
```

## Next steps on the new laptop

1. Clone the repository and enter the project directory.
2. Confirm Python is installed, then run the test command above.
3. Run the application with `python main.py`.
4. Review `documentation/09_improvements.md` and address the sale-line stock validation issue first.
5. Back up `data/` before using the app with real store data; do not commit real customer information or generated exports.

## Git hygiene

`.gitignore` excludes Python caches, virtual environments, local environment/credential files, editor metadata, coverage output, and generated report exports. Keep only fictional sample data in version control.
