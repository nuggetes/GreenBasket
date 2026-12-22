# 3. Functions and classes

## `main.py`

- `sample(store)`: accepts a Store, returns `None`. It exits if any master collection has records; otherwise inserts fixed demonstration suppliers, customers and products directly into dictionaries, computes expiry dates relative to today, then persists. Direct insertion is appropriate for seed setup but bypasses normal `add()` validation.
- `table(title, rows, columns)`: prints a heading, column labels and values. Empty rows print “No records.” It truncates displayed values to 24 characters; it does not return data.
- `ask(label)`: calls `input(label).strip()` and returns a string.
- `run()`: initializes Store and sample data, loops through the numbered menu, gathers inputs, calls Store, prints tables and catches errors. It returns `None`. Product/supplier/customer operations map menu keys to a collection and field list. Purchase/sale prompts collect lines until a blank ID. Inventory and analytics choices format service output.

## Helpers in `services.py`

- `money(value)`: converts via `Decimal(str(value))`, quantizes to `0.01`, returns Decimal cents.
- `dec(value)`: returns `Decimal(str(value))`, avoiding direct float conversion artifacts.

## `Store`

- `__init__(storage)`: loads three CSV collections as dictionaries keyed by `id`, plus purchase/sales/returns/movements JSON lists.
- `persist()`: writes master dictionaries using the matching field constants and transaction lists to their JSON filenames. `movements` is saved as `stock_movements.json`.
- `add(kind,row)`: rejects missing/duplicate ID; validates product price/quantity/supplier and customer membership; inserts and persists. It returns `None`.
- `update(kind,ident,changes)`: checks existence, mutates the dictionary row with `.update()`, persists. It does not revalidate changed fields.
- `delete(kind,ident)`: checks existence and transaction/product references, then deletes and persists. It returns `None` or raises `ValueError`.
- `purchase(supplier_id,lines)`: validates supplier and all `(product_id, quantity, unit_cost)` tuples before changing anything; increments stock, appends movements and transaction, persists, returns the purchase dictionary.
- `sale(customer_id,lines)`: validates customer and all `(product_id,quantity)` lines, expiry and stock before deductions. It snapshots each selling price, computes total, then decrements stock and records sale/movements. Returns bill dictionary.
- `cancel(bill_id)`: finds a completed bill, marks it cancelled, restores every item quantity and persists.
- `process_return(bill_id,product_id,quantity,approved)`: requires a completed sale, approval, no previous return for that bill/product, matching full original line quantity and non-expired product. It calculates an allocated refund, restores stock, logs return/movement and persists.
- `low_stock()`: returns products with quantity less than or equal to reorder level.
- `near_expiry(days)`: returns products with expiry in today through today+days.
- `purchase_expenditure()`: sums actual stored purchase transaction totals.
- `cost_of_goods_sold()`: estimates sold product cost using latest purchase cost, with selling price fallback, and subtracts returned units at that same latest cost.
- `gross_margin()`: returns net revenue minus estimated COGS.
- `returns_value()`: sums approved return refund values.
- `revenue()`: sums completed bill totals and subtracts approved refunds.
- `time_reports(period)`: groups completed bills by date, ISO week (`year-Wweek`) or month, reports bill count, gross item subtotal, discounts, net bill totals and average. Then subtracts returns from the original period’s net sales.
- `supplier_analytics()`: returns one row per supplier with purchase count, transaction value, and distinct product IDs in purchase lines, sorted descending by purchase value.
- `customer_analytics(customer_id=None)`: summarizes completed bills, spending after refunds, average and top three product names. Optional ID filters result.
- `category_analytics()`: aggregates stock units, cost-basis inventory value, quantities sold and allocated bill revenue by product category; subtracts returns.
- `product_report()`: aggregates stock, units sold and allocated bill revenue per product; subtracts approved returns.
- `report_rows(name)`: maps supported report names to service calculations; unknown names raise `ValueError`.
- `export_report(name,directory)`: creates destination directory, gets rows, creates a timestamped unique CSV name and writes header/data (or a message row for empty data); returns `Path`.

Examples: `store.low_stock()` produces a list; `store.export_report("monthly_sales", temp_path)` returns a path such as `.../monthly_sales_20261222_123456_123456.csv`.

## `Storage`

- `__init__(directory="data")`: stores a `Path`, creates directories with parents.
- `load_csv(name)`: returns `list[dict]`; missing file or `OSError`/`csv.Error` yields `[]`.
- `save_csv(name,rows,fields)`: opens UTF-8 CSV, writes header and rows.
- `load_json(name)`: returns parsed JSON, or `[]` for missing/unreadable/invalid JSON.
- `save_json(name,rows)`: writes indented JSON. Other write errors propagate to caller.
