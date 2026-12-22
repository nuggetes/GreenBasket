# 11. Revision notes

## One-page summary

GreenBasket is a Python standard-library terminal grocery manager. `main.py` owns menus and sample setup; `services.py` has the `Store` class for product/supplier/customer records, purchases, bills, returns and analytics; `storage.py` persists flat master records to CSV and nested transactions to JSON; `config.py` contains tax, discount and expiry settings. Store loads records at launch and saves after successful operations. Purchases increase stock; validated sales reduce it; cancellation and eligible return restore it. Analytics derive from saved records and selected reports export timestamped CSVs. Seven unittest methods run against temporary directories.

## File cheat sheet

| File | Role |
|---|---|
| `main.py` | Terminal menus, prompts, sample records, printed views |
| `services.py` | Validation, transactions, calculations, report rows and exports |
| `storage.py` | CSV/JSON read and write operations |
| `config.py` | Tax, membership discount and expiry constants |
| `tests/test_greenbasket.py` | Isolated service and report tests |
| `data/` | Local persistent records |
| `reports/exports/` | Generated report CSVs |

## Important functions

`run`, `sample`, `table`, `Store.add`, `update`, `delete`, `purchase`, `sale`, `cancel`, `process_return`, `low_stock`, `near_expiry`, `revenue`, `purchase_expenditure`, `cost_of_goods_sold`, `gross_margin`, `time_reports`, `supplier_analytics`, `customer_analytics`, `category_analytics`, `product_report`, `report_rows`, `export_report`; `Storage.load_csv`, `save_csv`, `load_json`, `save_json`.

## Formulas

- Item total = unit selling price × quantity.
- Subtotal = sum of item totals.
- Discount = subtotal × membership rate.
- Tax = (subtotal − discount) × 5%.
- Bill total = subtotal − discount + tax.
- Net revenue = completed bill totals − approved refunds.
- Purchase expenditure = sum of purchase transaction totals.
- Estimated COGS = completed sold quantity × latest purchase cost (fallback selling price) − returned quantity cost.
- Estimated gross margin = net revenue − estimated COGS.
- Average bill = net sales / completed bill count, or zero for no bills.

## Python concepts

Dicts for ID lookup; lists for histories; tuples for input lines; sets for distinct supplier products; loops and conditions for validation/menu flow; comprehensions and generator expressions for transformations; lambda sort key; classes and methods; CSV/JSON; Decimal; date/timedelta; exceptions; unittest and temporary directories.

## 3–5 minute explanation script

“GreenBasket is a terminal grocery store system built with Python’s standard library. It addresses daily store tasks: products and stock, suppliers, customers, purchases, billing and reports. The project separates concerns: `main.py` handles the numbered menus, `services.py` contains Store business rules, `storage.py` reads and writes files, and `config.py` keeps rates. Master data uses CSV because it is flat; purchase, sale and return histories use JSON because each transaction contains multiple nested lines. A purchase validates its supplier and every line before increasing stock. A sale validates the customer, products, quantities, expiry dates and available stock before any deduction, then calculates subtotal, member discount, tax and total with Decimal. Completed bills preserve their item prices. Cancellations and approved returns restore eligible stock; analytics exclude cancelled sales and subtract returns. The system exports selected report summaries as timestamped CSVs. Tests use temporary folders to avoid touching live data. One limitation is that COGS uses latest purchase cost instead of FIFO lots, so margin is an estimate; duplicate product lines in a sale also need aggregate validation. Those are clear next improvements.”

## Suggested live demo

1. Start with `python main.py`; show seeded product list.
2. Show low-stock or near-expiry inventory.
3. Record a purchase for a supplier-linked product and show stock increase.
4. Create a multi-item bill for a registered customer; point out discount/tax and receipt total.
5. Show stock movement and daily/monthly analytics.
6. Export product or category report, then show the printed path under `reports/exports`.
7. Mention tests: `python -m unittest discover -s tests -v`.
