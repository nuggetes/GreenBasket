# 8. Testing and error handling

Run `python -m unittest discover -s tests -v`. Discovery imports test modules, creates a fresh test case, runs `setUp()`, one test method and `tearDown()` for each test, then reports pass/failure.

## Existing tests

- `test_duplicate_and_update`: duplicate product ID raises `ValueError`; update changes stored price.
- `test_purchase_sale_and_return`: purchase increases stock, sale decreases it, approved return restores it, and repeat return is rejected.
- `test_reject_insufficient_and_expired`: refuses quantity beyond available stock and refuses a past-expiry product.
- `test_cancel_excluded_and_persistence`: canceled bill yields zero revenue and reload retains canceled status.
- `test_dependencies_prevent_delete`: product linked to a purchase cannot be deleted.
- `test_analytics_and_reports`: supplier totals, customer summary, category values, daily/weekly/monthly grouping, product units and CSV output are checked.
- `test_return_and_cancel_adjust_revenue_and_empty_analytics`: checks empty report behavior, return-refund adjustment, product units after return and cancellation exclusion.

Each test uses `TemporaryDirectory`; actual `data/` is not used. The analytics test checks CSVs can be read and have content but does not assert every field/value for each report.

## Error behavior

`Store` raises `ValueError` for duplicate IDs, missing records, invalid membership, missing supplier/customer/product, bad quantities, insufficient stock, expiry, duplicate return and dependency violations. `run()` catches `ValueError`/`KeyError`, plus a general `Exception` fallback, and prints a message instead of terminating. `Storage.load_csv/load_json` treat missing/corrupt files as empty. Save failures are not handled inside Storage.

Negative sale inventory is prevented by checking all requested quantities before the deduction loop. Input conversion like `int(ask(...))` can raise `ValueError`; main catches it. Some empty or malformed lines can still lead to confusing errors.

## Gaps in current tests

Not explicitly tested: all export headers and exact cell values; blank/empty export CSV; invalid date formats; bad/corrupt CSV; negative/zero purchase cost and quantity; multiple products with one invalid line proving rollback; multiple same-product sale lines exceeding stock when combined; tax rounding boundaries; all membership tiers; duplicate/partial return rules; cancellation duplicate; category returned quantity; return crossing dates; product update validation; supplier/customer deletion dependencies; failed file writes; sample non-overwrite behavior. The main interactive menu is smoke-tested manually, not automated with assertions.
