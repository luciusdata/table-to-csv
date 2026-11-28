#!/usr/bin/env python3
"""
02_table_to_csv.py — save an HTML table from a web page as CSV.

Lots of useful data hides in plain <table> tags: price lists,
league standings, spec sheets... This pulls the FIRST table on the
page (or the Nth one, see the --index flag) and writes it to a CSV
you can open in Excel or Google Sheets.

Run it:
    python 02_table_to_csv.py https://example.com/prices output.csv
    python 02_table_to_csv.py https://example.com/data out.csv --index 2
"""

import csv
import sys

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; StarterKitBot/1.0)"}


def table_to_csv(url: str, output_path: str, table_index: int = 0) -> None:
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")
    tables = soup.find_all("table")
    if not tables:
        print("No <table> found on that page. The data might be loaded by JavaScript.")
        sys.exit(1)
    if table_index >= len(tables):
        print(f"Page only has {len(tables)} table(s), index {table_index} doesn't exist.")
        sys.exit(1)

    table = tables[table_index]

    rows = []
    for tr in table.find_all("tr"):
        cells = tr.find_all(["th", "td"])
        # get_text with a separator keeps multi-part cells readable.
        rows.append([cell.get_text(" ", strip=True) for cell in cells])

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)

    print(f"Saved {len(rows)} rows to {output_path}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    index = 0
    for a in sys.argv[1:]:
        if a.startswith("--index="):
            index = int(a.split("=", 1)[1])
    if len(args) != 2:
        print("Usage: python 02_table_to_csv.py <url> <output.csv> [--index=N]")
        sys.exit(1)
    table_to_csv(args[0], args[1], index)
