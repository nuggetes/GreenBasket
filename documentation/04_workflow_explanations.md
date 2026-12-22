# 4. Workflow walkthroughs

## Startup and load

`main` guard → `run()` → `Storage()` → `Store(storage)` → `Storage.load_csv()` and `load_json()` → `sample(store)` → menu loop. If all master records are empty, sample creates records and calls `persist()`; existing data is not seeded over.

## Add, update and delete master records

Menu `1`, `2`, or `3` selects collection and fields → add gathers field strings → `Store.add()` checks ID and applicable rules → collection mutation → `persist()` → CSV write. Update gathers nonblank changes → `Store.update()` checks ID, applies changes, persists. Delete asks confirmation in terminal → `Store.delete()` checks references in products, purchases and sales → deletes only if safe → persist.

## Purchase

Menu `4` → product table → supplier ID and lines → `Store.purchase()` validates supplier and every item, quantity and cost first → increments each product quantity → appends movement per line and purchase record with historical unit cost → `persist()` → returns purchase for receipt display.

## Sale / bill

```mermaid
flowchart TD
  A[Menu collects customer and lines] --> B[Store.sale validates customer]
  B --> C{Each product exists, quantity positive, not expired, enough stock?}
  C -- no --> D[Raise ValueError; no stock deduction]
  C -- yes --> E[Snapshot item price and calculate subtotal]
  E --> F[Apply membership discount and tax]
  F --> G[Deduct stock and append movements]
  G --> H[Append completed bill and persist]
```

The sales service first normalizes/validates all lines, then calculates subtotal, discount, tax and total, and only then starts deductions. Item price and line total are stored in the bill.

## Cancellation and return

Cancellation: `run()` → `Store.cancel()` finds a completed bill → marks cancelled → restores all line quantities → persists. It does not create a return record. Return: menu asks bill/item/quantity/approval → `process_return()` validates completed sale, approval, duplicate, exact line quantity and expiry → calculates refund based on original bill total allocation → restores quantity → stores return and movement → persists.

## Analytics / export

Analytics menus call methods such as `supplier_analytics()`, `customer_analytics()`, `category_analytics()` and `time_reports()`. Report menu maps choices to report names → `export_report()` → `report_rows()` → create `reports/exports` → write timestamped CSV. Exports do not mutate store records.

```mermaid
flowchart LR
  Menu[main.run report menu] --> Export[Store.export_report]
  Export --> Select[report_rows selects calculation]
  Select --> Aggregate[service analytics from stored data]
  Aggregate --> CSV[write timestamped CSV]
  CSV --> Path[return file Path and print it]
```

## Adding supplier/customer

The same master-record add path is used. Supplier rows have ID/name/contact/address/categories. Customer rows have ID/name/contact/membership. Membership is checked against configured names, then the row is persisted to its CSV.
