"""
Session 7 Homework: Working with Text Files, JSON, and CSV
==========================================================
Domain Scenario: Payment Batch Reconciler

Complete Tasks 1-4 directly in this file, then run it inside your .venv:
  Windows PowerShell: python session7/homework.py
  macOS / Linux:      python3 session7/homework.py

Input files (already provided in data/):
  - data/hw_app.log          : plain-text service log
  - data/hw_rules.json       : JSON currency, FX rate, limit, and fee rules
  - data/hw_transactions.csv : raw merchant transactions (valid + malformed rows)

Output files (your code will create these inside output/):
  - output/alerts.txt
  - output/quarantined.csv
  - output/settlement_report.json

Expected verification numbers when all 4 tasks are complete:
  - Alert lines found in hw_app.log : 4
  - Valid transactions              : 5
  - Quarantined rows                : 5
  - Paid transactions               : 3
  - Gross USD                       : 1078.5
  - Fee USD (2.5%)                  : 26.96
  - Net USD                         : 1051.54
"""

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"


# ==============================================================================
# TASK 1: PLAIN TEXT FILES (.txt / .log) - STREAMING, WRITE ("w"), APPEND ("a")
# ==============================================================================
def extract_alert_lines(log_path: Path, out_path: Path) -> int:
    """Read a log file line-by-line and save WARN/ERROR entries to a text file.

    Requirements:
      1. If `log_path` does not exist, raise FileNotFoundError.
      2. Open `log_path` with encoding="utf-8" and stream it line-by-line
         using `for line in handle:` (do NOT load the whole file with .read()).
      3. Keep every stripped line that contains "WARN" or "ERROR".
      4. Ensure `out_path.parent` exists (`mkdir(parents=True, exist_ok=True)`).
      5. Open `out_path` in write mode ("w", encoding="utf-8") and write each
         alert line followed by "\n".
      6. Open `out_path` again in append mode ("a", encoding="utf-8") and append
         a summary line: f"Total alerts: {len(alerts)}\n"
      7. Return the number of alert lines found (int).
    """
    # TODO (Task 1): Implement extract_alert_lines.
    pass


# ==============================================================================
# TASK 2: JSON FILES - LOADING CONFIGURATION WITH json.load()
# ==============================================================================
def load_rules(rules_path: Path) -> dict:
    """Load JSON reconciliation rules from `rules_path`.

    Requirements:
      1. If `rules_path` does not exist, raise FileNotFoundError.
      2. Open `rules_path` with `with` and encoding="utf-8".
      3. Parse and return the JSON dictionary using `json.load(...)`.
    """
    # TODO (Task 2): Implement load_rules.
    pass


# ==============================================================================
# TASK 3: CSV FILES - DictReader VALIDATION + DictWriter QUARANTINE EXPORT
# ==============================================================================
def process_transactions(
    csv_path: Path,
    rules: dict,
    quarantine_path: Path,
) -> list[dict]:
    """Validate CSV rows against JSON rules and export bad rows to CSV.

    Validation rules for each row (raise ValueError with a short reason if invalid):
      1. `merchant_email` (stripped) must be non-empty and contain "@".
      2. `currency` (stripped, uppercased) must be in `rules["supported_currencies"]`.
      3. `amount` must convert to float and be strictly greater than 0.
      4. `amount_usd = round(amount * rules["fx_rates_to_usd"][currency], 2)`
         must be <= `rules["max_amount_usd"]`.

    Requirements:
      1. Open `csv_path` with encoding="utf-8" and newline="" using csv.DictReader.
      2. Loop with `enumerate(reader, start=2)` so `line_number` matches the CSV line.
      3. Use `try / except / else`:
           - try: validate the row and build a clean dict with keys:
             "tx_id", "merchant_email", "amount", "currency", "amount_usd", "status"
           - except ValueError as exc: collect a quarantine dict:
             {"line_number": line_number, "tx_id": raw_tx_id, "reason": str(exc)}
           - else: append the clean dict to `valid_transactions`.
      4. Ensure `quarantine_path.parent` exists and write all quarantined dicts
         using csv.DictWriter (encoding="utf-8", newline="") with:
           fieldnames=["line_number", "tx_id", "reason"]
         Always call `writer.writeheader()` before `writer.writerows(...)`.
      5. Return `valid_transactions`.
    """
    # TODO (Task 3): Implement process_transactions.
    pass


# ==============================================================================
# TASK 4: JSON REPORT - SERIALIZATION WITH json.dump() & PARAMETERS
# ==============================================================================
def build_and_save_report(
    valid_transactions: list[dict],
    alert_count: int,
    fee_rate: float,
    report_path: Path,
) -> dict:
    """Calculate paid totals and save a formatted JSON settlement report.

    Requirements:
      1. Filter `valid_transactions` to keep only rows where `tx["status"] == "paid"`.
      2. Calculate (rounded to 2 decimal places):
           - gross_usd: sum of `tx["amount_usd"]` for paid transactions
           - fee_usd:   round(gross_usd * fee_rate, 2)
           - net_usd:   round(gross_usd - fee_usd, 2)
      3. Build a report dictionary with keys:
           - "paid_count": len(paid_transactions)
           - "valid_count": len(valid_transactions)
           - "gross_usd": gross_usd
           - "fee_usd": fee_usd
           - "net_usd": net_usd
           - "alert_count": alert_count
           - "generated_at": datetime.now(timezone.utc)
      4. Ensure `report_path.parent` exists and write the report with json.dump():
           indent=2, ensure_ascii=False, sort_keys=True, default=str
         (Remember: `default=str` lets json.dump serialize `datetime` cleanly.)
      5. Return the report dictionary.
    """
    # TODO (Task 4): Implement build_and_save_report.
    pass


# ==============================================================================
# BONUS TASK (OPTIONAL): EUROPEAN SEMICOLON CSV EXPORT
# ==============================================================================
# Write an extra helper `export_paid_eu_csv(valid_transactions: list[dict], out_path: Path)`
# that writes ONLY paid transactions to `output/paid_eu.csv` using:
#   - delimiter=";"
#   - fieldnames=["tx_id", "amount_usd", "status"]
#   - extrasaction="ignore" (so extra keys in each dict are skipped safely)


# ==============================================================================
# RUN & VERIFY YOUR WORK
# ==============================================================================
def main() -> None:
    alerts_file = OUTPUT_DIR / "alerts.txt"
    quarantine_file = OUTPUT_DIR / "quarantined.csv"
    report_file = OUTPUT_DIR / "settlement_report.json"

    alert_count = extract_alert_lines(DATA_DIR / "hw_app.log", alerts_file)
    rules = load_rules(DATA_DIR / "hw_rules.json")
    valid_txs = process_transactions(DATA_DIR / "hw_transactions.csv", rules, quarantine_file)
    report = build_and_save_report(valid_txs, alert_count, rules["fee_rate"], report_file)

    print("Alert count:", alert_count)
    print("Valid transactions:", len(valid_txs))
    print("Report saved to:", report_file)
    print(json.dumps(report, indent=2, sort_keys=True, default=str))


main()
