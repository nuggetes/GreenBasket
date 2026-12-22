# 6. Data storage

## Formats

Products, suppliers and customers are tabular master data, so CSV is human-readable and straightforward to open as a spreadsheet. Purchases, sales and returns contain nested item lines, so JSON can represent lists and dictionaries without flattening them.

Example product CSV row (headers included in the actual file):

```csv
id,name,category,unit,price,quantity,reorder,expiry,supplier_id
A1,Apple,Fruit,kg,2.00,5,1,2027-01-21,S1
```

Example purchase JSON structure:

```json
[{"id":"P0001","supplier_id":"S1","date":"2026-12-22","items":[{"product_id":"A1","quantity":2,"unit_cost":"1.00"}],"total":"2.00"}]
```

Sales store bill ID, customer ID, date, item list (product ID, quantity, historical selling price and line total), subtotal, discount, tax, total and status. Return rows include ID, bill ID, product ID, quantity, refund, status and date. Movements include date, product ID, movement type, signed quantity and reference.

## Load and save

`Store.__init__` asks Storage to load each file. Missing/corrupt CSV/JSON returns an empty list. Master rows are keyed into dictionaries. `persist()` writes all master records and all transaction arrays after each successful mutation. Files live under `data/`, unless tests pass a temporary directory.

At restart, records are reconstructed from disk, so state survives the process. Writes are direct file writes; there is no transaction journal, file lock or atomic temp-file replacement. A crash during write could leave a damaged file. CSV bad headers/semantic invalid values are not deeply validated on load.

## Consistency

Business methods validate purchase/sale lines before stock changes, then update quantities and append transaction/movement records before persisting. This avoids ordinary partial validation failures but does not provide database-grade atomicity if the process or filesystem fails mid-persist. Cancelled sales restore stock; approved returns restore once per bill/product under the current full-line return rule. Product deletion checks transaction references. Product prices in sale lines preserve historical selling prices.

The application stores quantities on products as strings because CSV values are strings; methods convert them with `int()` for arithmetic and write back string quantities. Money in JSON is stringified Decimal values, then reconstructed through `Decimal` for calculations.
