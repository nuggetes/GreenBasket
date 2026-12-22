# 9. Critical review and improvements

## Actual limitations and correctness risks

1. **Split duplicate product lines can overdraw stock.** `sale()` validates each requested line against the same original quantity independently. If a bill repeats the same product ID twice, each line may pass even when their combined quantity exceeds stock; the deduction loop can then create negative stock. Combine requested quantities by product before validation.
2. **Updates bypass validation.** `Store.update()` accepts arbitrary changes. A user can set negative quantity, invalid price, unknown supplier or invalid membership/date. Reuse validation from `add()` for changed fields.
3. **Category quantities ignore returns.** `category_analytics()` subtracts refunds from revenue but does not subtract returned units from `quantity_sold`. Product report does subtract units.
4. **Return model is restrictive.** Only full original line quantity can be returned once per bill/product; partial or multiple staged returns are disallowed. This may be deliberate simplification but should be stated.
5. **COGS and inventory value are estimates.** Latest purchase cost is used for all sales/on-hand stock, regardless of when stock was bought. No per-lot FIFO records exist. Opening inventory falls back to selling price.
6. **Gross/net terminology differs by screen.** Time report `gross_sales` is subtotal before discount and tax; `net_sales` uses bill total after tax and subtracts refunds. Store revenue is total collected after tax and returns. A judge may ask whether revenue should exclude tax.
7. **Customer most purchased summary includes all completed line units even after return**, while spending is reduced for returns. The product report does net units.
8. **Supplier “products supplied” only counts IDs present in recorded purchases**, not all products assigned to supplier, which is a valid but specific interpretation.
9. **Atomic persistence is limited.** In-memory state changes before multiple files are written. A write failure could leave memory/disk partly out of sync. No rollback, backup, lock or atomic replace is present.
10. **Analytics assume consistent historical JSON.** They index required keys directly; malformed records can fail.
11. **Menu error handling is broad.** General exceptions are converted to user messages and may obscure programming bugs. `except (ValueError, KeyError, InvalidOperation if False else ValueError)` is an unnecessarily odd expression; `InvalidOperation` is imported in services but not used in main. Prefer explicit exception types.
12. **Current menus do not expose every original requested report**, such as supplier-wise purchase detail and customer-wise bill row export (customer report is a summary), or top three least sellers / revenue leaders / daily and weekly CSV export. Service report export supports only the seven listed names.

## Optional improvements, ordered by value

- Normalize sale lines by product ID, validate aggregate quantity and add a regression test.
- Centralize record validators and apply them on add/update/load.
- Record immutable unit cost per sale line using FIFO lots for auditable COGS.
- Store return quantity cumulatively and refund allocation/tax treatment explicitly.
- Define whether sales revenue excludes tax, then use clear names (`gross_subtotal`, `discount`, `tax`, `net_collected`).
- Correct category/customer returned units and test them.
- Add report variants for transaction-level supplier/customer history and daily/weekly exports.
- Use atomic write-to-temp then replace, and persist transaction + inventory together in a database if concurrent use is needed.
- Add input helper functions for dates, decimals and positive integers, and narrow exception handling.

These improvements are not implemented by this documentation task.
