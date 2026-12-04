# Notes

- `parsed_logs()` is a generator: it reads one line at a time and yields only valid records. A malformed line is reported and does not stop the stream.
- `groupby()` needs the input sorted by the same key first, so error records are sorted by hour before grouping.
- `chain()` and `islice()` provide an iterator-based way to select the first ten error records without building another full list.
- `defaultdict(list)` collects response times by service. A dictionary comprehension calculates the per-service average.
- `reduce()` and the built-in `max()` return the same maximum response time.
- The 100,000-record comparison is a small local demonstration, not a universal benchmark. Timing depends on the machine and Python version. The explicit loop is easier to debug for multi-step processing; a comprehension is compact for a simple transformation.
