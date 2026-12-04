# Day 16 – Exception Handling and Functional Data Processing

This is my Day 16 practice work. I worked through the three situations from the assignment: handling a payment file without stopping at bad rows, reading server logs, and checking sales numbers against a SQL-style report.

I kept each task in its own folder so the code, input and output are easy to find. The output files are from running the programs with the sample data included here.

## What is inside?

### Set 1 – Payment File Ingestion
- Reads payment rows from a CSV file.
- Uses a custom exception hierarchy and handles each invalid row separately.
- Uses a context manager for the audit log.
- Summarises failures with `Counter` and totals by payment mode with `defaultdict`.

### Set 2 – Server Log Analytics
- Reads log records lazily with a generator.
- Reports malformed lines and continues processing.
- Uses `groupby`, `chain`, `islice`, `defaultdict` and `reduce`.
- Compares a comprehension and a normal loop on 100,000 records.

### Set 3 – Sales Analytics and SQL Reconciliation
- Calculates category revenue, top customers, high/low value rows, monthly sales, repeat customers and average basket value.
- Groups order counts by region and city.
- Raises a custom `DataQualityError` for rows with a missing price.
- Includes the SQL Server query used for the category revenue comparison.

## Run the programs

Open a terminal in the required set folder and run:

```bash
python main.py
```

The sample input files are kept beside each program. Running the program again will regenerate its output (and the audit log in Set 1).

## Folder layout

- `Set-1-Payment-File-Ingestion/`
- `Set-2-Server-Log-Analytics/`
- `Set-3-Sales-Analytics-and-SQL-Reconciliation/`

Each folder has the Python source, sample input, captured output, test cases and notes. Set 3 also includes the equivalent SQL query.

**Small note about Set 3:** the assignment mentions matching the Day 6 SQL Server report. That database export was not part of the material available for this task, so I compared Python with the equivalent SQL aggregation over the same accepted sample rows. The notes explain what to replace when the Day 6 result is available.
