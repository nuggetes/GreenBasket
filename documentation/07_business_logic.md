# 7. Business logic and calculations

## Stock and expiry

Purchase adds quantity to the product. Sale checks expiry and available quantity first, then subtracts sold quantity. Cancellation restores each line. Approved return restores a full matching original line if the item is not expired. `low_stock()` uses quantity `<= reorder`, so exactly at the threshold is considered low. `near_expiry(days)` includes today through the inclusive end date. Sale rejects expiry strictly before today; an item expiring today is allowed.

## Money

For line price `p` and quantity `q`, item total is `p × q`. Subtotal is the sum of line totals. Discount = subtotal × membership rate, rounded to cents. Tax = (subtotal − discount) × 5%, rounded to cents. Bill total = subtotal − discount + tax.

Example for $10 subtotal, gold 7%: discount $0.70, tax on $9.30 = $0.47, total $9.77.

`money()` uses Decimal quantized to cents. `dec()` constructs Decimal from strings.

## Purchase expenditure, revenue and margin

Purchase expenditure is `sum(purchase["total"])`. Gross sales in time reports is the sum of completed bill subtotals (pre-discount, pre-tax). `revenue()` sums completed bill totals (after discount and tax) and subtracts approved return refunds. Canceled bills are excluded.

COGS estimate uses each product's latest recorded purchase unit cost for every completed sale quantity; if no purchase is recorded, it uses the item's historical selling price as fallback. Returned quantities subtract that same estimated cost. Gross margin = net revenue − estimated COGS. Because purchase lot/date costs are not attached to sale items, this is not FIFO or exact historical COGS.

## Customer and supplier

Supplier value sums purchase totals; count is number of purchase transactions; products supplied is distinct product IDs across their purchase lines. Customer bills include completed bills only, total spending is bill total less refunds, and average is spending divided by count (zero for no bills). Most purchased products are sorted by units and the top three names shown.

## Categories and products

Category quantity sold sums completed line quantities and subtracts returned quantity indirectly only in product report; category report's `quantity_sold` currently sums sales without subtracting returns. Category and product revenue allocate final bill total proportionally by each item's pre-discount line subtotal, then subtract the stored refund. Inventory value multiplies on-hand quantity by latest purchase cost, or selling price fallback. These are useful summaries, with limits noted in the review.

## Time groups

Daily key: ISO calendar date. Weekly key: ISO year and week (`YYYY-Www`). Monthly key: `YYYY-MM`. Each group contains completed bill count, gross subtotal, discounts, net bill total minus refunds, and average net sales per completed bill. Canceled bills do not count. Refund is assigned to its original sale's period.

## Reports

`report_rows()` supports `products`, `suppliers`, `customers`, `low_stock`, `near_expiry`, `categories`, `monthly_sales`. `export_report()` writes the returned rows under `reports/exports` with a name and timestamp. An empty report still creates a CSV with a `message` header/value.
