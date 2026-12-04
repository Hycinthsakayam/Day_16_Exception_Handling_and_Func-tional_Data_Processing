# Test cases

| Case | Expected behaviour |
|---|---|
| Valid sales row | Included in all relevant summaries |
| Missing price | `DataQualityError` is printed, row skipped, pipeline continues |
| Repeated customer | Customer appears in repeat-customer result |
| Multiple rows in one month | Revenue is added into one monthly total |
| High-value row | Revenue at or above Rs.1,000 enters high partition |
| Nested grouping | Region contains city-level order counts |
| SQL comparison | Python and SQL-equivalent category totals match for identical accepted rows |
