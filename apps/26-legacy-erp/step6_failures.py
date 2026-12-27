"""Step 6, failure modes: when in doubt, stop writing and hand back to the rep."""
from step3_data import changed_tables
from step4_request_path import ERP, Connector, Replica, Workflow, draft_order

PO = "Customer C001, PO B7. Please send 5 x ACME-BEARING."


def scenarios() -> dict:
    erp = ERP()
    replica = Replica(erp)
    connector, workflow = Connector(erp, replica), Workflow()
    results = {}

    results["replica 45 minutes behind"] = f"stock shown as {draft_order(PO, connector, 1, now=45).lines[0]['stock']}"

    order = draft_order(PO, connector, 2)
    workflow.approve(order, "rep-1")
    connector.month_end = True
    connector.pump(workflow, now=1)
    results["month-end close"] = order.note

    connector.month_end = False
    erp.drop_next_reply = True
    connector.pump(workflow, now=2)
    replica.sync(5)
    connector.pump(workflow, now=6)
    copies = erp.db.execute("SELECT COUNT(*) FROM ORDHDR WHERE CUSPO=?", (order.key,)).fetchone()[0]
    results["reply lost, then retry"] = f"{order.status}, {copies} order in the ERP"

    held = draft_order("Customer C002, PO B8. 1 x ACME-SEAL.", connector, 3)
    results["customer on credit hold"] = "; ".join(held.problems)

    erp.db.execute("ALTER TABLE STKBAL RENAME COLUMN QTYOH TO QTY_ON_HAND")
    results["ERP patch moved a field"] = f"mapping stopped for {', '.join(changed_tables(erp.db))}"
    return results
