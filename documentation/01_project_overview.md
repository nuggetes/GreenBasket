# 1. Project overview

## What GreenBasket does

GreenBasket is a terminal grocery store manager. It stores products, suppliers and customers; records purchases and sales; adjusts stock; processes cancellations and returns; summarizes sales and inventory; and exports selected reports to CSV. It addresses the bookkeeping problem of maintaining stock and sales in one small local application.

The experience is command-line only. `main.py` displays numbered menus and asks for typed values. There is no GUI or external package dependency.

## How it works

At startup, `main.run()` constructs `Storage`, then `Store`. Store loads CSV and JSON files from `data/`. `sample()` adds demonstration records only if all three master collections are empty. The menu calls Store methods for business rules. A successful mutation calls `Store.persist()`, which writes master records to CSV and transactions to JSON. Reports are assembled from the current in-memory records; exports go under `reports/exports/`.

## Architecture

```mermaid
flowchart TD
  User --> Main[main.py: menus, prompts, display]
  Main --> Store[services.py: Store business logic]
  Store --> Storage[storage.py: Storage]
  Storage --> Files[(data/*.csv and data/*.json)]
  Store --> Reports[report rows and calculations]
  Reports --> Exports[(reports/exports/*.csv)]
  Tests[tests/test_greenbasket.py] --> Store
  Tests --> Storage
```

`main.py` is the presentation layer, `services.py` the business/domain layer, and `storage.py` the persistence layer. `config.py` centralizes tax, membership discounts and expiry warning days. The test module calls the service directly, avoiding interactive prompts.

## Data path example

For a sale, the menu collects customer and product IDs and quantities and calls `Store.sale()`. Store validates all lines, calculates the bill, decrements quantities, appends stock movements and a sale record, then calls `persist()`. Storage writes the updated product CSV and sales/movement JSON. At the next launch, the same data is loaded again.

## Main capabilities

- Product, supplier, customer list/add/search/update/delete menus.
- Purchases and multi-item bills with stock checks.
- Sale cancellation and approved returns.
- Low-stock and near-expiry lists, stock movements and inventory value.
- Supplier, customer, category and daily/weekly/monthly analytics.
- CSV exports for products, suppliers, customers, low-stock, near-expiry, categories and monthly sales.
- Built-in `unittest` coverage using temporary data directories.
