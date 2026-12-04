# Payment ingestion error summary

Input file: `payments.csv` (200 data rows)

| Result | Count |
|---|---:|
| Accepted rows | 195 |
| Failed rows | 5 |
| `InvalidAmountError` | 3 |
| `ReconciliationError` | 1 |
| `ValidationError` | 1 |

The three invalid-amount rows cover a non-numeric amount, a negative amount and a blank amount. One row repeats a settlement reference, and one row has a blank payment mode. Processing continues after each rejected row.

Accepted amount by payment mode:

| Mode | Total |
|---|---:|
| CARD | Rs.64,855.50 |
| NEFT | Rs.66,984.00 |
| UPI | Rs.64,676.00 |

The run also created `audit.log`; its final line is `Audit closed`, confirming that the context manager closed the file.
