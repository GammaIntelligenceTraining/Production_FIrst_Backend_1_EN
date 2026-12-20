# Session 7 Cheat Sheet: Files, `pathlib`, JSON, and CSV

Short reference for reading/writing text files, cross-platform paths, JSON, CSV, and `try / except / else / finally` + `raise`.

---

## 1. Plain Text Files & `pathlib.Path`

| Construct / Method | What It Does | Common Use Case |
| :--- | :--- | :--- |
| `with open("file.txt", "r", encoding="utf-8") as f:` | Opens a file and closes it automatically on block exit | Safe plain-text reading/writing (never leaks handles) |
| `mode="r" / "w" / "a" / "x"` | Read / Overwrite / Append / Create-only | `"a"` for appending logs, `"w"` for fresh output files |
| `f.read()` | Reads the entire file into one string | Small config or text files |
| `for line in f:` | Reads one line at a time (constant memory) | Large log files or data exports |
| `Path(__file__).resolve().parent` | Folder containing the current `.py` file | Resolving `data/...` regardless of terminal directory |
| `base_dir / "data" / "orders.csv"` | Joins path segments for Windows, macOS, and Linux | Avoiding hardcoded `/` or `\` path bugs |
| `path.exists()` | Returns `True` if the file or folder exists | Checking inputs before reading |
| `path.mkdir(parents=True, exist_ok=True)` | Creates missing folders without failing if they exist | Preparing an `output/` folder before writing |

Avoid manual `open()` / `close()` because an exception before `.close()` leaves the OS file handle open; use `with` instead.

```python
# Manual open/close (risky if an exception occurs before close):
f = open("data/service_events.txt", mode="r", encoding="utf-8")
text = f.read()
f.close()

# Recommended: auto-closing context manager + line streaming:
with open("data/service_events.txt", mode="r", encoding="utf-8") as f:
    for line in f:
        if "ERROR" in line:
            print(line.strip())
```

---

## 2. JSON (`json` module)

Remember the `s` suffix: `load`/`dump` work with **file handles**; `loads`/`dumps` work with **strings** in memory.

| Method / Parameter | What It Does | Common Use Case |
| :--- | :--- | :--- |
| `json.load(f)` / `json.loads(s)` | Parses JSON from a file / string into Python dicts/lists | Reading `config.json` or an API body |
| `json.dump(obj, f, ...)` / `json.dumps(obj, ...)` | Serializes a Python object to a file / string | Saving reports or building HTTP JSON responses |
| `indent=2` | Formats output with 2-space indentation | Human-readable JSON files |
| `ensure_ascii=False` | Keeps UTF-8 characters instead of `\uXXXX` | Readable international names and currency symbols |
| `sort_keys=True` | Sorts dictionary keys alphabetically | Stable output for clean diffs |
| `separators=(",", ":")` | Removes extra spaces after commas and colons | Compact JSON strings for APIs and logs |
| `default=str` | Converts unsupported types (e.g., `datetime`, `Path`) to `str` | Avoiding `TypeError: Object is not JSON serializable` |
| `json.JSONDecodeError` | Raised on broken JSON syntax | Handling malformed input safely |

The snippet below writes a JSON file containing a `datetime` value and parses a compact JSON string inside a `try/except` block.

```python
import json
from datetime import datetime, timezone

payload = {"service": "ledger", "ts": datetime.now(timezone.utc)}
with open("snapshot.json", mode="w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, ensure_ascii=False, sort_keys=True, default=str)

raw = json.dumps({"ok": True, "count": 4}, separators=(",", ":"))
try:
    data = json.loads(raw)
except json.JSONDecodeError as exc:
    print(f"Bad JSON at col {exc.colno}: {exc.msg}")
```

---

## 3. CSV (`csv` module)

Always pass `encoding="utf-8"` and `newline=""` when opening CSV files (without `newline=""`, Windows inserts blank rows when writing).

| Method / Parameter | What It Does | Common Use Case |
| :--- | :--- | :--- |
| `csv.reader(f, delimiter=",")` | Yields each row as `list[str]` | Headerless CSVs or custom delimiters |
| `csv.DictReader(f, delimiter=",")` | Yields each row as `dict[str, str]` keyed by header | Safe access by column name (`row["amount"]`) |
| `csv.writer(f)` | Writes list rows (`writerow`, `writerows`) | Simple tabular exports |
| `csv.DictWriter(f, fieldnames=[...])` | Writes dict rows (`writeheader`, `writerows`) | Structured CSV exports with fixed column order |
| `delimiter=";"` | Uses semicolon instead of comma | European Excel CSV files |
| `extrasaction="ignore"` | Skips dict keys not listed in `fieldnames` | Exporting a subset of fields without `ValueError` |
| `quoting=csv.QUOTE_MINIMAL / QUOTE_ALL` | Controls when fields are wrapped in quotes | Handling commas inside values cleanly |

The example below writes selected columns from a list of dictionaries to a CSV file while ignoring extra keys.

```python
import csv

rows = [{"order_id": "ORD-1001", "amount": 149.5, "internal_note": "skip"}]
with open("export.csv", mode="w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["order_id", "amount"],
        extrasaction="ignore",
        quoting=csv.QUOTE_MINIMAL,
    )
    writer.writeheader()
    writer.writerows(rows)
```

---

## 4. `try / except / else / finally` & `raise`

Use `raise` to reject invalid values explicitly, and put success-only logic inside `else` so `except` stays narrow.

```python
try:
    amount = float(row["amount"])
    if amount <= 0:
        raise ValueError(f"Non-positive amount: {amount}")
except ValueError as exc:
    quarantined.append({"order_id": row["order_id"], "reason": str(exc)})
else:
    valid_orders.append(amount)
finally:
    rows_seen += 1
```
