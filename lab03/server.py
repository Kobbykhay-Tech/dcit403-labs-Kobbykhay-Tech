import os
import csv
from datetime import date
from mcp.server.fastmcp import FastMCP

server = FastMCP("community-pharmacy")
STOCK_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pharmacy_stock.csv")


def read_stock():
    with open(STOCK_FILE, newline="") as f:
        return list(csv.DictReader(f))


@server.tool()
def check_stock(item: str, strength: str = "") -> list[dict]:
    """Return the stock rows for a medicine whose name contains `item`.
    Give `strength` (for example "500mg") to narrow the result."""
    rows = [r for r in read_stock() if item.lower() in r["item"].lower()]
    if strength:
        rows = [r for r in rows if strength.lower() in r["strength"].lower()]
    return rows


@server.tool()
def search_items(keyword: str) -> list[dict]:
    """Find stock rows where the keyword appears in the item name, strength or form,
    for example "syrup" or "tablets"."""
    k = keyword.lower()
    return [r for r in read_stock() if any(k in r[col].lower() for col in ("item", "strength", "form"))]


@server.tool()
def list_expiring(days: int) -> list[dict]:
    """Return items that expire within `days` days, soonest first, with days_left
    (negative means already expired)."""
    today = date.today()
    found = []
    for r in read_stock():
        left = (date.fromisoformat(r["expiry_date"]) - today).days
        if left <= days:
            found.append({**r, "days_left": left})
    return sorted(found, key=lambda r: r["days_left"])


if __name__ == "__main__":
    server.run()