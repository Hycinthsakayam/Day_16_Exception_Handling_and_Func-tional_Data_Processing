# Notes

- `PaymentError` is the parent exception. `ValidationError` and `ReconciliationError` sit below it; `InvalidAmountError` is a specialised validation error.
- The `AuditFile` context manager owns the audit file and closes it in `__exit__`, including when an exception leaves the `with` block.
- The row parser uses `raise ... from exc` to keep the original conversion/key error as the cause.
- Each row is handled independently, so one bad payment does not stop the remaining file. Bare `except:` and empty `except` blocks are avoided because they hide the real problem.
- `Counter` counts failures by exception type and `defaultdict(Decimal)` totals accepted amounts by payment mode.
