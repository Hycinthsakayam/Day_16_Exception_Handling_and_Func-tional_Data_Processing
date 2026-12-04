from collections import defaultdict
from itertools import groupby, chain, islice
from functools import reduce
from pathlib import Path
from time import perf_counter
import tracemalloc

def parsed_logs(path):
    """Yield valid records one at a time; report malformed lines and continue."""
    with Path(path).open(encoding="utf-8") as file:
        for line_no, line in enumerate(file, start=1):
            parts = line.strip().split("|")
            try:
                if len(parts) != 5:
                    raise ValueError("expected 5 pipe-separated fields")
                timestamp, level, service, response, message = parts
                hour = timestamp[11:13]
                if len(hour) != 2 or not hour.isdigit():
                    raise ValueError("invalid timestamp hour")
                response_ms = int(response)
                if response_ms < 0:
                    raise ValueError("negative response time")
                yield {"hour": hour, "level": level, "service": service,
                       "response_ms": response_ms, "message": message,
                       "timestamp": timestamp}
            except (ValueError, IndexError) as exc:
                print(f"Malformed line {line_no}: {exc}")

def loop_error_counts(records):
    counts = {}
    for record in records:
        if record["level"] == "ERROR":
            hour = record["hour"]
            counts[hour] = counts.get(hour, 0) + 1
    return counts

def comprehension_error_counts(records):
    return {hour: sum(1 for item in records if item["hour"] == hour and item["level"] == "ERROR")
            for hour in sorted({item["hour"] for item in records})}

def measure(label, function, records):
    tracemalloc.start()
    start = perf_counter()
    result = function(records)
    elapsed = perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{label}: {elapsed:.4f}s | peak memory {peak / 1024:.1f} KiB | error hours {len(result)}")

def make_records(count):
    for index in range(count):
        yield {"hour": f"{index % 24:02d}",
               "level": "ERROR" if index % 7 == 0 else "INFO",
               "service": f"service-{index % 4}",
               "response_ms": 40 + index % 900,
               "message": f"event-{index}"}

if __name__ == "__main__":
    records = list(parsed_logs("server.log"))
    print("\nSERVER LOG SUMMARY")
    print("Valid records:", len(records))
    sorted_errors = sorted((r for r in records if r["level"] == "ERROR"), key=lambda r: r["hour"])
    print("Error count by hour:")
    for hour, group in groupby(sorted_errors, key=lambda r: r["hour"]):
        print(f"{hour}: {sum(1 for _ in group)}")
    first_ten = list(islice(chain(sorted_errors, ()), 10))
    print("First 10 errors:")
    for item in first_ten:
        print(f"   {item['hour']} | {item['service']} | {item['message']}")
    by_service = defaultdict(list)
    for record in records:
        if record["level"] == "ERROR":
            by_service[record["service"]].append(record["response_ms"])
    print("Average error response time by service:")
    for service, times in sorted(by_service.items()):
        print(f"{service}: {sum(times) / len(times):.1f} ms")
    maximum = reduce(lambda best, item: max(best, item["response_ms"]), records, 0)
    print("Maximum response time (reduce):", maximum, "ms")
    print("Maximum response time (max):", max(r["response_ms"] for r in records), "ms")

    print("\n100,000-LINE PROCESSING COMPARISON")
    measure("Comprehension", comprehension_error_counts, list(make_records(100_000)))
    measure("Explicit loop", loop_error_counts, list(make_records(100_000)))
