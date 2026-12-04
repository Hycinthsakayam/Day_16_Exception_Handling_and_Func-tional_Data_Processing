# Notes

- Six analytics are kept as separate functions: category revenue, top customers, high/low value partition, month-wise sales, repeat customers, and average basket value.
- `Counter` is useful for category totals, customer ranking and repeat-customer counts. List/dict comprehensions and generator expressions keep the straightforward transformations compact.
- `statistics.mean()` calculates the average basket across order IDs. `itertools.groupby()` is used only after sorting by the grouping keys.
- A missing price raises `DataQualityError`. The loader catches it for that row, records the rejection and continues with valid rows.
- The SQL comparison uses the same accepted rows and the same `SUM(price * quantity) GROUP BY category` logic. The assignment sheet refers to a Day 6 SQL Server report, but its actual result/export was not included here; therefore this is a reproducible SQL-equivalent check, not a claim that a live Day 6 database was queried. Replace the SQL-side values with the Day 6 export for a true reconciliation.
- A plain loop is clearer when validation, multiple updates, logging, or row-level exception handling are required. A comprehension is usually better for a short, single-purpose transformation.
