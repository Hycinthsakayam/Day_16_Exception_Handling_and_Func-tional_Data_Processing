import csv
from collections import Counter
from itertools import groupby
from statistics import mean
from pathlib import Path

class DataQualityError(Exception):
    """Raised when a sales row is missing a required price."""

def load_sales(path):
    valid, rejected = [], []
    with Path(path).open(newline="", encoding="utf-8") as file:
        for line_no, row in enumerate(csv.DictReader(file), start=2):
            try:
                if not row.get("price", "").strip():
                    raise DataQualityError("missing price")
                record = {
                    "order_id": row["order_id"].strip(),
                    "customer": row["customer"].strip(),
                    "category": row["category"].strip(),
                    "region": row["region"].strip(),
                    "city": row["city"].strip(),
                    "order_date": row["order_date"].strip(),
                    "price": float(row["price"]),
                    "quantity": int(row["quantity"]),
                }
                if record["price"] < 0 or record["quantity"] <= 0:
                    raise ValueError("price must be non-negative and quantity positive")
                record["revenue"] = record["price"] * record["quantity"]
                record["month"] = record["order_date"][:7]
                valid.append(record)
            except DataQualityError as exc:
                rejected.append((line_no, str(exc)))
                print(f"DataQualityError on CSV row {line_no}: {exc}; skipped")
            except (ValueError, KeyError) as exc:
                rejected.append((line_no, str(exc)))
                print(f"Invalid row {line_no}: {exc}; skipped")
    return valid, rejected

def revenue_by_category(rows):
    totals = Counter()
    for row in rows:
        totals[row["category"]] += row["revenue"]
    return dict(sorted(totals.items()))

def top_customers(rows, limit=3):
    totals = Counter()
    for row in rows:
        totals[row["customer"]] += row["revenue"]
    return totals.most_common(limit)

def partition_orders(rows, threshold=1000):
    high = [r for r in rows if r["revenue"] >= threshold]
    low = [r for r in rows if r["revenue"] < threshold]
    return high, low

def monthly_sales(rows):
    return {
        month: sum(r["revenue"] for r in rows if r["month"] == month)
        for month in sorted({r["month"] for r in rows})
    }

def repeat_customers(rows):
    counts = Counter(r["customer"] for r in rows)
    return sorted(name for name, count in counts.items() if count > 1)

def average_basket(rows):
    baskets = {}
    for row in rows:
        baskets.setdefault(row["order_id"], []).append(row["revenue"])
    order_totals = [sum(values) for values in baskets.values()]
    return mean(order_totals) if order_totals else 0.0

def sql_style_category_revenue(rows):
    """Mirror SQL GROUP BY using a separately sorted/grouped Python pass."""
    result = {}
    ordered = sorted(rows, key=lambda row: row["category"])
    for category, category_rows in groupby(ordered, key=lambda row: row["category"]):
        result[category] = sum(row["revenue"] for row in category_rows)
    return result

def nested_region_city_counts(rows):
    result = {}
    for row in rows:
        region = row["region"]
        city = row["city"]
        result.setdefault(region, {}).setdefault(city, 0)
        result[region][city] += 1
    return result

def grouped_region_city_counts(rows):
    result = {}
    ordered = sorted(rows, key=lambda r: (r["region"], r["city"]))
    for region, region_rows in groupby(ordered, key=lambda r: r["region"]):
        result[region] = {}
        for city, city_rows in groupby(region_rows, key=lambda r: r["city"]):
            result[region][city] = sum(1 for _ in city_rows)
    return result

if __name__ == "__main__":
    sales, rejected = load_sales("sales.csv")
    print("\nSALES ANALYTICS REPORT")
    print(f"Valid rows: {len(sales)} | Rejected rows: {len(rejected)}")
    print("1. Revenue by category:")
    for category, amount in revenue_by_category(sales).items():
        print(f"   {category}: Rs.{amount:.2f}")
    print("2. Top customers:")
    for customer, amount in top_customers(sales):
        print(f"   {customer}: Rs.{amount:.2f}")
    high, low = partition_orders(sales)
    print(f"3. High-value rows (>= Rs.1000): {len(high)} | Low-value rows: {len(low)}")
    print("4. Month-wise sales:")
    for month, amount in monthly_sales(sales).items():
        print(f"   {month}: Rs.{amount:.2f}")
    print("5. Repeat customers:", ", ".join(repeat_customers(sales)))
    print(f"6. Average basket value: Rs.{average_basket(sales):.2f}")
    print("\nREGION -> CITY -> ORDER COUNT")
    for region, cities in nested_region_city_counts(sales).items():
        print(f"{region}: {cities}")
    grouped = grouped_region_city_counts(sales)
    print("Nested grouping matches loop grouping:", grouped == nested_region_city_counts(sales))

    # Compare two independent implementations of the same GROUP BY aggregate.
    sql_result = sql_style_category_revenue(sales)
    python_result = revenue_by_category(sales)
    print("\nPYTHON VS SQL RECONCILIATION (same accepted rows)")
    print("Category | Python total | SQL-equivalent total | Difference")
    for category in sorted(set(python_result) | set(sql_result)):
        py_value = python_result.get(category, 0.0)
        sql_value = sql_result.get(category, 0.0)
        print(f"{category} | {py_value:.2f} | {sql_value:.2f} | {py_value - sql_value:.2f}")
    print("Differences:", "None" if python_result == sql_result else "Review filters, null handling, or rounding")
