"""Kod komponentu app-billing (symulacja) - faktury."""
from pathlib import Path


def version() -> str:
    return (Path(__file__).resolve().parents[1] / "VERSION").read_text(encoding="utf-8").strip()


VAT = 0.23


def invoice_number(order_id: str) -> str:
    return "FV/" + order_id.split("-")[-1]


def get_invoice_pdf(order: dict) -> dict:
    """Operacja getInvoicePdf (api.json) - CCD2-6. order = wynik app-orders getOrder (contracts/app-orders.json)."""
    net = round(order["total"], 2)
    vat = round(net * VAT, 2)
    lines = [f"FAKTURA {invoice_number(order['id'])}", f"Zamowienie {order['id']}, klient {order['customer']}"]
    lines += [f"{i['sku']} x{i['qty']} {i['price']:.2f}" for i in order["items"]]
    lines += [f"Netto {net:.2f}", f"VAT 23% {vat:.2f}", f"Brutto {net + vat:.2f}"]
    return {"number": invoice_number(order["id"]), "contentType": "application/pdf",
            "content": "\n".join(lines).encode("utf-8"), "gross": round(net + vat, 2)}


PAYMENT_DAYS = 7


def create_proforma(order: dict, issued: str = None) -> dict:
    """Operacja createProforma (api.json) - CCD2-7. order = wynik app-orders getOrder (np. po reorder)."""
    from datetime import date, timedelta
    day = date.fromisoformat(issued) if issued else date.today()
    net = round(order["total"], 2)
    gross = round(net + round(net * VAT, 2), 2)
    return {"number": "PF/" + order["id"].split("-")[-1], "order": order["id"], "gross": gross,
            "issued": day.isoformat(), "dueDate": (day + timedelta(days=PAYMENT_DAYS)).isoformat()}


def send_invoice_email(order: dict, email: str, notify, orders) -> dict:
    """Operacja sendInvoiceEmail (api.json) - CCD2-8.
    notify = klient app-api notify (zespol CCD, contracts/app-api.json, app-api >= 0.4.0);
    orders = klient app-orders (mark_invoiced, contracts/app-orders.json)."""
    inv = get_invoice_pdf(order)
    sent = notify("email", email, f"Faktura {inv['number']} do zamowienia {order['id']}: {inv['gross']:.2f} PLN brutto")
    orders.mark_invoiced(order["id"], inv["number"])
    return {"invoice": inv["number"], "notification": sent["id"], "status": sent["status"]}


if __name__ == "__main__":
    print(get_invoice_pdf({"id": "ORD-1", "customer": "C-1", "items": [], "total": 0.0}))
