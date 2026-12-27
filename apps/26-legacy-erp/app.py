#!/usr/bin/env python3
"""Recipe 26: connect an AI order workflow to an old ERP with no API. Runs all seven steps."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # for common/

from step1_clarify import REQUIREMENTS
from step2_numbers import estimate
from step3_data import decode_date, export_items, new_database
from step4_request_path import ERP, Connector, Replica, Workflow, draft_order
from step5_evals import run_evals
from step6_failures import PO, scenarios
from step7_rollout import PLAN_WEEKS, gate, next_stage, weeks_waiting


def title(n, name):
    print(f"\n=== Step {n}: {name} " + "=" * (50 - len(name)))


def main():
    title(1, "Clarify")
    print("Task:  ", REQUIREMENTS.task)
    print("Writes:", ", ".join(REQUIREMENTS.writes))

    title(2, "Numbers")
    for key, value in estimate().items():
        print(f"{key:34} {value:,}")

    title(3, "Data")
    print("ERP date 126360 is", decode_date(126360))
    print("Nightly file (no cost prices):", export_items(new_database())[0][:70], "...")

    title(4, "Request path")
    erp = ERP()
    replica = Replica(erp)
    connector, workflow = Connector(erp, replica), Workflow()
    order = draft_order(PO, connector, 1)
    print("Draft:", order.key, order.lines)
    workflow.approve(order, "rep-1")
    connector.pump(workflow, now=1)
    print("After write:", order.status)
    replica.sync(3)
    connector.pump(workflow, now=3)
    print("After the replica shows it:", order.status, "as ERP order", order.erp_number)

    title(5, "Evals")
    scores = run_evals()
    print(scores)

    title(6, "Failure modes")
    for name, outcome in scenarios().items():
        print(f"{name:28} -> {outcome}")

    title(7, "Rollout")
    print("Plan (weeks):", PLAN_WEEKS)
    print(f"Approvals: {weeks_waiting(True)} weeks filed together, {weeks_waiting(False)} one by one")
    passed = gate(scores, bounced_share=0.0007, signed_off={"ERP owner", "sales operations lead"})
    print("Gate passed:", passed, "->", next_stage("shadow (read only)", passed))


if __name__ == "__main__":
    main()
