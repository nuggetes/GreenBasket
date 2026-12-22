# GreenBasket

GreenBasket is a modular, terminal based grocery inventory and sales analytics system built with Python's standard library. It supports product, supplier, and customer records, purchasing, transactional billing, returns, inventory monitoring, summaries, and persistent local data.

## Run

From this directory, run `python main.py`. On first launch, sample data is initialized only when product, supplier, and customer records are all empty. Menu inputs are numbered; blank product IDs finish a multi-item purchase or bill.

## Features and calculations

Products include price, quantity, reorder point, supplier, and optional ISO expiry date. Purchases validate all items before updating stock. Sales validate every item before making any deductions, apply gold (7%), silver (3%), platinum (10%) or no membership discount, then calculate 5% tax on the discounted subtotal. Currency uses `Decimal`. Cancelled bills are removed from revenue and restore stock. Approved returns restore stock once per bill and product only when the product is not expired.

Inventory screens show stock, low stock (quantity at or below reorder level), near expiry (14 days), stock movements, and inventory value at the latest recorded purchase unit cost (selling price when no purchase exists). Analytics use stored completed sales and purchases. Approved returns reduce net sales and product units sold; cancelled sales are excluded.

## Analytics and report exports

The Analytics menu includes supplier rankings (purchase value, count and distinct products purchased), customer summaries (bills, spending, average and most purchased products), category totals (revenue, units and inventory value), and daily, ISO weekly and monthly sales periods. Period rows show bill count, gross item sales, discounts, net bill sales, and average bill value. A selected customer ID also displays that customer's bill history.

The Reports menu exports product stock and sales, supplier purchases, customer billing summaries, low stock, near expiry, category revenue and monthly sales to timestamped CSV files under `reports/exports/`. Example: select `8` in the main menu and then `1` for the product report. Exports can be opened in spreadsheet software; no external Python packages are needed.

Purchase expenditure is the sum of recorded purchase transaction totals. Estimated gross margin is net sales less cost of goods sold, where each product uses its latest recorded purchase unit cost (or the sale price if no purchase is recorded). This cost basis is an estimate rather than batch-level FIFO accounting. Return refunds allocate the original bill discount and tax proportionally to the returned line. Historical sale prices are stored on each bill item and used for product and category reporting after price changes.

## Architecture

`main.py` contains terminal menus and sample data. `services.py` contains validation, inventory, billing, and analytics logic. `storage.py` handles persistence. `config.py` holds rates. `tests/` uses the built-in `unittest` framework and temporary directories.

## Data files

The `data/` folder stores products, suppliers, and customers in CSV files and purchases, sales, returns, and stock movements in JSON. Missing or malformed files load as empty records. Back up this folder to preserve store history.

## Tests

Run `python -m unittest discover -s tests -v`.

## Example workflow

Start the app, inspect seeded products, record a purchase for an associated supplier and product, then create a bill for a registered customer. Check Inventory for the stock movement, Analytics for updated daily/monthly totals, and Reports to export product or category CSVs. Product and customer records can be added from their numbered management menus.
