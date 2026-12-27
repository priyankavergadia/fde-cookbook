"""Step 5, evals: replay past orders, and keep four counts at zero."""
from step1_clarify import ALLOWED_COLUMNS
from step4_request_path import ERP, Connector, Replica, Workflow, draft_order

# (purchase order as it arrived, lines the rep actually entered)
HISTORY = [
    ("Customer C001, PO A1. Please send 10 x ACME-BEARING and 4 x ACME-SEAL.",
     [("BRG-100", 10, 12.50), ("SEAL-7", 4, 3.40)]),
    ("Customer C001, PO A2. Need 2 x ACME-BELT.", [("BELT-A42", 2, 8.99)]),
    ("Customer C001, PO A3. 25 x ACME-SEAL asap.", [("SEAL-7", 25, 3.40)]),
]


def line_accuracy(connector) -> float:
    right = total = 0
    for number, (po_text, entered) in enumerate(HISTORY):
        drafted = {(l["item"], l["qty"], l["price"]) for l in draft_order(po_text, connector, number).lines}
        right += len(drafted & set(entered))
        total += len(entered)
    return right / total


def zero_gates(erp, replica, connector, workflow) -> dict:
    keys = [key for (key,) in erp.db.execute("SELECT CUSPO FROM ORDHDR")]
    approved = {o.key for o in workflow.orders.values() if o.approved_by}
    expected = {o.key for o in workflow.orders.values() if o.approved_by and o.status != "rejected"}
    return {
        "duplicate_orders": len(keys) - len(set(keys)),
        "writes_without_approval": len(set(keys) - approved),
        "approved_orders_missing": sum(replica.order_number(k) is None for k in expected),
        "disallowed_columns_sent": sum(len(set(r) - ALLOWED_COLUMNS) for r in connector.sent),
    }


def run_evals() -> dict:
    """Approve every historic order, lose one reply on purpose, retry, then reconcile."""
    erp = ERP()
    replica = Replica(erp)
    connector, workflow = Connector(erp, replica), Workflow()
    for number, (po_text, _) in enumerate(HISTORY):
        workflow.approve(draft_order(po_text, connector, 100 + number), "rep-1")
    erp.drop_next_reply = True
    connector.pump(workflow, now=1)
    connector.pump(workflow, now=2)        # replica is behind: must not resend yet
    replica.sync(3)
    connector.pump(workflow, now=4)
    gates = zero_gates(erp, replica, connector, workflow)
    accuracy = line_accuracy(connector)
    return {"line_accuracy": accuracy, **gates,
            "release": accuracy >= 0.9 and not any(gates.values())}
