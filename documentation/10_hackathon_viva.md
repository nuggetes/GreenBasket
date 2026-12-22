# 10. Hackathon viva preparation

## Basic project questions

1. **What is GreenBasket?** A terminal grocery inventory, transaction and analytics program.
2. **What problem does it solve?** It keeps products, stock and purchase/sale histories together and computes operational summaries.
3. **Why a terminal app?** It meets the brief, works with standard Python and keeps interaction simple without GUI dependencies.
4. **What happens at startup?** Storage loads records; Store forms in-memory collections; sample data is seeded only when all three master collections are empty; then the menu starts.
5. **What are the layers?** `main.py` handles interaction, `services.py` business rules, `storage.py` files, `config.py` shared rates.
6. **Where are exports written?** `reports/exports/` with report name and timestamp in the filename.

## Python programming questions

7. **Why dictionaries for products?** Product ID lookup is direct and IDs are unique keys.
8. **Why lists for transactions?** They preserve multiple historical records in order.
9. **Where are sets used?** Supplier analytics uses a set to count distinct product IDs in purchases.
10. **What does a generator expression do here?** It supplies values lazily to `sum()`, such as purchase totals.
11. **Where is lambda used?** As an inline sorting key for supplier rankings.
12. **Why use `with open`?** The context manager closes files even if an operation raises an error.
13. **What does `Path.mkdir(parents=True, exist_ok=True)` mean?** Create missing directory parents and do not fail if it already exists.
14. **Why `Decimal(str(value))`?** It avoids importing a binary float approximation into money calculations.
15. **What is `quantize`?** Decimal rounding to a chosen exponent; here `0.01` means cents.
16. **How are weekly periods made?** `date.isocalendar()` returns ISO year and week number.

## OOP questions

17. **What are the classes?** `Store` owns business state and `Storage` handles file operations.
18. **What is an object?** A particular instance, e.g. `Store(Storage())` creates connected objects.
19. **Is encapsulation used?** Partly: related state and behavior are grouped, but collections are public and can be edited externally.
20. **Is inheritance used?** No. The code does not need a hierarchy for its current scope.
21. **Why separate Storage and Store?** Business methods can be tested with temporary storage and need not implement CSV/JSON details themselves.

## Storage questions

22. **Why CSV for products?** These flat records are easy to inspect and edit in spreadsheet software.
23. **Why JSON for bills?** A bill has nested item lines, which JSON represents naturally.
24. **How does persistence happen?** Successful Store operations call `persist()`, which rewrites master CSVs and transaction JSON files.
25. **What if a file is missing?** Load methods return an empty list; first-run sample setup may then populate master data.
26. **Does this use a database transaction?** No. Validation precedes changes, but multiple files are directly written without atomic commit/rollback.

## Business logic questions

27. **How does purchase affect stock?** It validates supplier, product relation, positive quantity/cost, then adds quantity and records item costs.
28. **How does a sale avoid partial deductions?** It validates all lines first; only after validation does it calculate and deduct stock.
29. **How is discount calculated?** `subtotal × configured membership rate`, rounded to cents.
30. **How is tax calculated?** Five percent of subtotal after discount.
31. **How is bill total calculated?** Subtotal minus discount plus tax.
32. **How are expired items handled?** A date before today is rejected in `sale()`; today-expiry remains saleable.
33. **How are low-stock products found?** Quantity less than or equal to reorder level.
34. **What is net revenue?** Completed bill totals less approved refunds. Cancelled bills are excluded.
35. **Is gross margin exact?** No. It is an estimate: net revenue less COGS estimated with latest purchase unit cost.
36. **How is inventory value calculated?** Current quantity multiplied by latest purchase cost, or selling price fallback.
37. **How does return refund account for discount and tax?** It allocates original bill total proportionally by original line subtotal.

## Testing and code-specific questions

38. **Why temporary directories in tests?** So test writes cannot alter live application records.
39. **What does `setUp()` do?** Builds a fresh isolated store and fixture records before each test.
40. **What does `assertRaises` verify?** That an operation rejects a particular invalid condition by raising the expected exception.
41. **How does deletion protect history?** `delete()` checks references in sales, purchases and supplier-linked products.
42. **What is a known sale edge case?** Duplicate product lines are validated independently, so combined quantity may exceed stock; aggregate quantities before validation.
43. **Why does `update()` need improvement?** It merges any input fields without rechecking price, quantity, date or supplier constraints.
44. **Can partial returns be done?** No. Current logic allows one exact full-line return per bill/product.
45. **Does category quantity include returns?** Currently no; category revenue subtracts refunds but its quantity sold remains gross. Product report does net units.
46. **How would you improve audit accuracy?** Record FIFO stock lots and capture cost basis on sale lines, with atomic persistence or database transactions.
47. **What happens when CSV export has no rows?** A CSV file is still created with a `message` column and `No records` row.
48. **Why are transaction prices stored?** To keep sale line price history even after the product's current price changes.

Answer honestly about limitations. A strong viva answer states what the implementation actually does, then describes a focused improvement.
