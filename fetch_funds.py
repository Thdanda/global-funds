"""Download Vested's Global Funds export and save it as funds.json."""
import csv, io, json, sys, time, urllib.request
from datetime import datetime, timezone

URL = "https://vestedfinance.com/global-funds/screener/?gfv2_export=1"
MIN_FUNDS = 300  # fewer than this means a broken download: keep yesterday's file

def download():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (daily fund updater)"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8-sig")
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            time.sleep(30)
    sys.exit("Could not download the export")

def parse(text):
    rows = list(csv.reader(io.StringIO(text.lstrip("\ufeff"))))
    start = next((i for i, r in enumerate(rows) if r and r[0] == "Global Fund Name"), None)
    if start is None:
        sys.exit("Header row not found: Vested may have changed the export format")
    columns = rows[start]
    funds = [r for r in rows[start + 1:] if len(r) == len(columns)]
    return columns, funds

if __name__ == "__main__":
    columns, funds = parse(download())
    if len(funds) < MIN_FUNDS:
        sys.exit(f"Only {len(funds)} funds found, not saving")
    data = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "columns": columns, "rows": funds}
    with open("funds.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Saved {len(funds)} funds")
