# Session 7 Notes: Files, pathlib, JSON, and CSV
# Run from the repository root inside your .venv:
#   Windows PowerShell: python session7/handout.py
#   macOS / Linux:      python3 session7/handout.py

import csv
import json
from datetime import datetime, timezone
from pathlib import Path


# ------------------------------------------------------------------
# 1. Plain text files (.txt) with built-in open()
# ------------------------------------------------------------------
# Resolve our folder once so this script works no matter which folder
# you run it from. In a quick standalone script inside `session7/`,
# you can just write: open("data/service_events.txt", ...)
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

events_file = str(DATA_DIR / "service_events.txt")
notes_file = str(OUTPUT_DIR / "session_notes.txt")

# Manual open / close. Works, but if an error happens before file.close(),
# the OS file handle stays open (a real problem in long-running servers).
file = open(events_file, mode="r", encoding="utf-8")
full_text = file.read()
file.close()
print("Read characters (manual):", len(full_text))

# Preferred: `with` closes the file automatically even if an exception occurs.
# Always pass encoding="utf-8" so Windows does not fall back to cp1252.
with open(events_file, mode="r", encoding="utf-8") as f:
    text = f.read()

# Streaming line-by-line: unlike .read(), this keeps only one line in memory.
# Use this pattern for log files or any large text file.
alerts = []
with open(events_file, mode="r", encoding="utf-8") as f:
    for line in f:
        cleaned = line.strip()
        if "WARN" in cleaned or "ERROR" in cleaned:
            alerts.append(cleaned)

print("Alert lines found:", len(alerts))

# File modes:
#   "r" - read (default; fails if file does not exist)
#   "w" - write (creates file or overwrites existing contents)
#   "a" - append (adds to the end without erasing existing lines)
#   "x" - exclusive create (fails with FileExistsError if file already exists)
with open(notes_file, mode="w", encoding="utf-8") as f:
    f.write("Service log summary\n")
    for entry in alerts:
        f.write(f"- {entry}\n")

with open(notes_file, mode="a", encoding="utf-8") as f:
    f.write("Scan complete.\n")


# ------------------------------------------------------------------
# 2. Cross-platform paths with pathlib.Path
# ------------------------------------------------------------------
# String paths like "data\\orders.csv" break across OSes, and relative
# strings break if the script is launched from another working directory.
#
# Path(__file__).resolve().parent points to the folder of THIS file.
# The `/` operator joins segments with the right separator for your OS.
config_path = BASE_DIR / "data" / "config.json"
orders_path = BASE_DIR / "data" / "orders.csv"

if not config_path.exists():
    raise FileNotFoundError(f"Missing config file: {config_path}")


# ------------------------------------------------------------------
# 3. JSON files and strings (json module)
# ------------------------------------------------------------------
# Rule of thumb:
#   load / dump   -> read/write a file handle
#   loads / dumps -> read/write a Python string (e.g. API payloads, logs)

# Read JSON file -> Python dict
with config_path.open(mode="r", encoding="utf-8") as f:
    config = json.load(f)

print("Loaded service:", config["service_name"])

# Write Python dict -> JSON file
#   indent=2           : human-readable formatting
#   ensure_ascii=False : keep UTF-8 characters instead of \uXXXX escapes
#   sort_keys=True     : stable key order for clean diffs
#   default=str        : fallback for non-JSON types like datetime or Path
snapshot = {
    "service": config["service_name"],
    "generated_at": datetime.now(timezone.utc),
    "source": config_path,
}
snapshot_path = OUTPUT_DIR / "config_snapshot.json"
with snapshot_path.open(mode="w", encoding="utf-8") as f:
    json.dump(snapshot, f, indent=2, ensure_ascii=False, sort_keys=True, default=str)

# In-memory JSON strings: compact wire output with separators=(",", ":")
compact = json.dumps({"ok": True, "currencies": config["supported_currencies"]}, separators=(",", ":"))
parsed = json.loads(compact)
print("Compact JSON:", compact)
print("Parsed currencies:", parsed["currencies"])

# Always guard json.loads() on external input with json.JSONDecodeError
try:
    json.loads("{broken json")
except json.JSONDecodeError as exc:
    print(f"Caught bad JSON at col {exc.colno}: {exc.msg}")


# ------------------------------------------------------------------
# 4. CSV files (csv module)
# ------------------------------------------------------------------
# Always open CSV files with encoding="utf-8" and newline="".
# Without newline="", Windows inserts blank lines between written rows.

# 4a. csv.reader -> each row is a list of strings (useful when there is no header)
with orders_path.open(mode="r", encoding="utf-8", newline="") as f:
    reader = csv.reader(f, delimiter=",")
    header = next(reader)
    first_row = next(reader)
print("csv.reader header:", header, "| first order:", first_row[0])

# 4b. csv.writer -> write rows from lists (here using European ';' delimiter)
eu_csv = OUTPUT_DIR / "eu_summary.csv"
with eu_csv.open(mode="w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter=";", quoting=csv.QUOTE_MINIMAL)
    writer.writerow(["order_id", "amount", "currency"])
    writer.writerows([["ORD-1001", "149.50", "USD"], ["ORD-1002", "89.00", "EUR"]])

# 4c. csv.DictWriter -> write dicts by column name
#     extrasaction="ignore" skips dict keys not listed in fieldnames
clean_csv = OUTPUT_DIR / "clean_orders.csv"
sample_rows = [
    {"order_id": "ORD-1001", "amount": 149.50, "currency": "USD", "note": "ignored"},
    {"order_id": "ORD-1002", "amount": 89.00, "currency": "EUR", "note": "ignored"},
]
with clean_csv.open(mode="w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["order_id", "amount", "currency"],
        extrasaction="ignore",
        quoting=csv.QUOTE_MINIMAL,
    )
    writer.writeheader()
    writer.writerows(sample_rows)


# ------------------------------------------------------------------
# 5. Putting it together: csv.DictReader + try / except / else + raise
# ------------------------------------------------------------------
# DictReader maps columns by header name (row["amount"]) instead of index,
# so reordering columns in the CSV does not silently break your code.
#
# try    -> parse & validate one row (raise ValueError on bad business data)
# except -> quarantine the bad row without crashing the whole batch
# else   -> runs ONLY when try succeeded with zero exceptions
# finally -> runs for every row regardless of pass or fail

valid_orders = []
quarantined = []
rows_processed = 0

with orders_path.open(mode="r", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    for line_num, row in enumerate(reader, start=2):
        try:
            amount = float(row["amount"])
            currency = row["currency"].strip().upper()
            if amount <= 0:
                raise ValueError(f"amount must be positive, got {amount}")
            if currency not in config["supported_currencies"]:
                raise ValueError(f"unsupported currency '{currency}'")

            usd_amount = round(amount * config["fx_rates_to_usd"][currency], 2)
            order = {
                "order_id": row["order_id"].strip(),
                "email": row["customer_email"].strip().lower(),
                "amount_usd": usd_amount,
                "status": row["status"].strip().lower(),
            }
        except ValueError as exc:
            quarantined.append({"line_number": line_num, "order_id": row["order_id"], "reason": str(exc)})
        else:
            valid_orders.append(order)
        finally:
            rows_processed += 1

print(f"Processed {rows_processed} rows -> {len(valid_orders)} valid, {len(quarantined)} quarantined")

# Save quarantined rows to CSV and summary to JSON
with (OUTPUT_DIR / "quarantined.csv").open(mode="w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["line_number", "order_id", "reason"])
    writer.writeheader()
    writer.writerows(quarantined)

paid_orders = [o for o in valid_orders if o["status"] == "paid"]
gross_usd = round(sum(o["amount_usd"] for o in paid_orders), 2)
summary = {
    "service": config["service_name"],
    "rows_processed": rows_processed,
    "valid_count": len(valid_orders),
    "quarantined_count": len(quarantined),
    "paid_count": len(paid_orders),
    "gross_usd": gross_usd,
}

with (OUTPUT_DIR / "settlement_summary.json").open(mode="w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, sort_keys=True)

print("Summary written:", json.dumps(summary, indent=2))
