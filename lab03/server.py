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
    The stock list uses generic names only. If the user gives a brand name, pass the
    generic name instead: Panadol -> paracetamol, Coartem -> artemether-lumefantrine,
    Zyrtec -> cetirizine, Augmentin or Amoxil -> amoxicillin, ORS -> oral rehydration salts.
    Give `strength` (for example "500mg") to narrow the result. If nothing is found,
    try search_items with part of the generic name before saying it is out of stock."""
    rows = [r for r in read_stock() if item.lower() in r["item"].lower()]
    if strength:
        rows = [r for r in rows if strength.lower() in r["strength"].lower()]
    return rows


@server.tool()
def search_items(keyword: str) -> list[dict]:
    """Find stock rows where the keyword appears in the item name, strength or form,
    for example "syrup", "tablets" or "lumefantrine". Search with words from the generic
    name, never a brand name."""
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


def write_stock(rows):
    with open(STOCK_FILE, "w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        out.writeheader()
        out.writerows(rows)


def refused(reason):
    return {"ok": False, "message": f"Sale not recorded: {reason}"}


@server.tool()
def record_sale(item: str, strength: str, qty: int) -> dict:
    """ACTION - records a sale and lowers the stock count. This changes the stock file.
    Use only when the user says something was sold or asks to sell it.
    item: medicine name; strength: exact strength such as "500mg"; qty: packs sold, at least 1."""
    if qty < 1:
        return refused(f"quantity must be 1 or more, not {qty}.")
    rows = read_stock()
    hits = [r for r in rows if item.lower() in r["item"].lower() and r["strength"].lower() == strength.lower()]
    if not hits:
        return refused(f"{item} {strength} is not in stock.")
    if len(hits) > 1:
        return refused("that matches more than one product: "
                       + "; ".join(f"{r['item']} {r['strength']} {r['form']}" for r in hits))
    row = hits[0]
    if date.fromisoformat(row["expiry_date"]) < date.today():
        return refused(f"{row['item']} {row['strength']} expired on {row['expiry_date']}.")
    on_hand = int(row["quantity"])
    if qty > on_hand:
        return refused(f"only {on_hand} packs of {row['item']} {row['strength']} are left.")
    row["quantity"] = str(on_hand - qty)
    write_stock(rows)
    cost = qty * float(row["unit_price_ghs"])
    return {"ok": True, "message": f"Recorded: {qty} x {row['item']} {row['strength']} = GHS {cost:.2f}. "
                                   f"{row['quantity']} packs left.",
            "stock_left": int(row["quantity"]), "total_ghs": round(cost, 2)}


if __name__ == "__main__":
    server.run()