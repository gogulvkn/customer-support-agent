"""In-memory state: orders, tickets, refund requests, escalations."""
import json
import itertools
from pathlib import Path

ORDERS = json.loads((Path(__file__).parent / "data" / "orders.json").read_text())
tickets, refunds, escalations = [], [], []
_ids = itertools.count(1)


def get_order(order_id: str):
    return ORDERS.get(order_id.strip().upper())


def add_ticket(issue, order_id=None):
    t = {"id": f"TCK-{next(_ids):04d}", "issue": issue, "order_id": order_id, "status": "open"}
    tickets.append(t)
    return t


def add_refund(order_id, amount, reason):
    r = {"id": f"RFD-{next(_ids):04d}", "order_id": order_id, "amount": amount,
         "reason": reason, "status": "pending_approval"}
    refunds.append(r)
    return r


def decide_refund(refund_id, approve: bool):
    for r in refunds:
        if r["id"] == refund_id.strip().upper() and r["status"] == "pending_approval":
            r["status"] = "approved" if approve else "rejected"
            if approve:
                ORDERS[r["order_id"]]["status"] = "refunded"
            return f"{r['id']} {r['status']}"
    return "Refund not found or already decided"


def add_escalation(summary, reason):
    e = {"id": f"ESC-{next(_ids):04d}", "reason": reason, "summary": summary, "status": "open"}
    escalations.append(e)
    return e


def resolve_escalation(esc_id):
    for e in escalations:
        if e["id"] == esc_id.strip().upper():
            e["status"] = "resolved"
            return f"{e['id']} resolved"
    return "Escalation not found"
