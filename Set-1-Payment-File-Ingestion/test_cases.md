# Test cases

| Case | Input condition | Expected behaviour |
|---|---|---|
| Valid row | Positive amount and unique reference | Accepted and added to mode total |
| Text amount | `not-a-number` | `InvalidAmountError` counted; next row continues |
| Negative amount | Amount below zero | `InvalidAmountError` counted |
| Duplicate reference | Reference already seen | `ReconciliationError` counted |
| Blank required field | Missing mode | `ValidationError` counted |
| Blank amount | Empty amount field | `InvalidAmountError` counted |
