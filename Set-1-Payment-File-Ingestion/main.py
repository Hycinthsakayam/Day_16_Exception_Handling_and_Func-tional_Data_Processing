import csv
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

class PaymentError(Exception):
    """Base exception for payment ingestion errors."""
class ValidationError(PaymentError):
    """A payment row contains invalid data."""
class ReconciliationError(PaymentError):
    """A payment cannot be reconciled with its settlement reference."""
class InvalidAmountError(ValidationError):
    """Payment amount is missing, non-numeric, or not positive."""

class AuditFile:
    """Context manager that always closes the audit file."""
    def __init__(self, path):
        self.path = path
        self.file = None
    def __enter__(self):
        self.file = self.path.open("w", newline="", encoding="utf-8")
        self.file.write("Payment ingestion audit\n")
        return self.file
    def __exit__(self, exc_type, exc, tb):
        if self.file and not self.file.closed:
            self.file.write("Audit closed\n")
            self.file.close()
        return False

def parse_row(row, seen_refs):
    try:
        payment_id = row["payment_id"].strip()
        mode = row["mode"].strip().upper()
        reference = row["reference"].strip()
        raw_amount = row["amount"].strip()
    except KeyError as exc:
        raise ValidationError(f"Missing column: {exc.args[0]}") from exc
    if not payment_id or not mode or not reference:
        raise ValidationError("Required field is blank")
    try:
        amount = Decimal(raw_amount)
    except (InvalidOperation, ValueError) as exc:
        raise InvalidAmountError(f"Invalid amount '{raw_amount}'") from exc
    if amount <= 0:
        raise InvalidAmountError(f"Amount must be positive: {amount}")
    if reference in seen_refs:
        raise ReconciliationError(f"Duplicate reference: {reference}")
    seen_refs.add(reference)
    return payment_id, mode, amount

def ingest(path, audit_path):
    failures = Counter()
    totals = defaultdict(Decimal)
    accepted = 0
    seen_refs = set()
    with AuditFile(Path(audit_path)) as audit:
        with Path(path).open(newline="", encoding="utf-8") as source:
            reader = csv.DictReader(source)
            for line_no, row in enumerate(reader, start=2):
                try:
                    payment_id, mode, amount = parse_row(row, seen_refs)
                except InvalidAmountError as exc:
                    failures["InvalidAmountError"] += 1
                    audit.write(f"ROW {line_no}: InvalidAmountError: {exc}\n")
                except ReconciliationError as exc:
                    failures["ReconciliationError"] += 1
                    audit.write(f"ROW {line_no}: ReconciliationError: {exc}\n")
                except ValidationError as exc:
                    failures["ValidationError"] += 1
                    audit.write(f"ROW {line_no}: ValidationError: {exc}\n")
                except (ValueError, KeyError) as exc:
                    failures[type(exc).__name__] += 1
                    audit.write(f"ROW {line_no}: {type(exc).__name__}: {exc}\n")
                else:
                    accepted += 1
                    totals[mode] += amount
                    audit.write(f"ROW {line_no}: ACCEPTED {payment_id} {mode} {amount:.2f}\n")
    return accepted, failures, totals

if __name__ == "__main__":
    accepted, failures, totals = ingest("payments.csv", "audit.log")
    print("PAYMENT FILE INGESTION REPORT")
    print("Accepted rows:", accepted)
    print("Failed rows:", sum(failures.values()))
    for error, count in sorted(failures.items()):
        print(f"{error}: {count}")
    print("Total amount by payment mode:")
    for mode, amount in sorted(totals.items()):
        print(f"{mode}: Rs.{amount:.2f}")
    print("Audit file closed:", Path("audit.log").open(encoding="utf-8").read().endswith("Audit closed\n"))
