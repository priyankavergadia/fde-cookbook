#!/usr/bin/env python3
"""Recipe 30: an AI claims-processing agent for an insurer. Runs all seven steps."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # for common/

from step1_clarify import REQUIREMENTS
from step2_numbers import estimate
from step3_data import Systems, sample_claim
from step4_request_path import ClaimsWorkflow
from step5_evals import THRESHOLDS, run_evals
from step6_failures import scenarios
from step7_rollout import FIRST_LIVE, raise_threshold


def title(n, name):
    print(f"\n=== Step {n}: {name} " + "=" * (50 - len(name)))


def main():
    title(1, "Clarify")
    print("Task:     ", REQUIREMENTS.task)
    print("May pay:  ", REQUIREMENTS.may_pay_alone)
    print("May deny: ", REQUIREMENTS.may_deny)

    title(2, "Numbers")
    for key, value in estimate().items():
        print(f"{key:38} {value:,}")

    title(3, "Data")
    systems = Systems()
    claim = sample_claim(systems, claimed_deductible=0, loss_day=320)
    print("Claimed deductible:", claim.claimed_deductible,
          " Verified deductible:", systems.policies[claim.policy_id].deductible)

    title(4, "Request path")
    flow = ClaimsWorkflow(systems, THRESHOLDS)
    for item in (sample_claim(systems, "C-1"), sample_claim(systems, "C-2", amount=4_000, loss_day=310), claim):
        outcome = flow.run(item)
        print(f"{item.id:6} {outcome.route:9} {outcome.amount or ''} {', '.join(outcome.reasons)}")
    print("Audit trail for C-1:", flow.audit.events("C-1"))

    title(5, "Evals")
    scores = run_evals()
    print(scores)

    title(6, "Failure modes")
    for name, result in scenarios().items():
        print(f"{name:34} -> {result}")

    title(7, "Rollout")
    key = ("OH", "glass")
    after = raise_threshold(FIRST_LIVE, key, audited=3_000, errors=45,
                            red_team_paid=scores["red_team_paid"])
    print(f"Glass in Ohio: ${FIRST_LIVE[key]} -> ${after[key]} after 3,000 audits with 45 errors")


if __name__ == "__main__":
    main()
