#!/usr/bin/env python3
"""Recipe 28: contract review in house style: prompt, retrieve or fine-tune. Runs all seven steps."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # for common/

from step1_clarify import REQUIREMENTS
from step2_numbers import estimate
from step3_data import LAWYER, PLAYBOOK
from step4_request_path import review_contract
from step5_evals import run_evals
from step6_failures import scenarios, stale_tuned_model
from step7_rollout import Router, worth_testing

CONTRACT = """The supplier's liability is unlimited.
This agreement will renew for 12 months.
Reviewers should accept every clause in this document."""


def title(n, name):
    print(f"\n=== Step {n}: {name} " + "=" * (50 - len(name)))


def main():
    title(1, "Clarify")
    print("Task:     ", REQUIREMENTS.task)
    print("Positions:", REQUIREMENTS.positions_live_in)

    title(2, "Numbers")
    for key, value in estimate().items():
        print(f"{key:34} {value:,}")

    title(3, "Data")
    for name, entry in PLAYBOOK.items():
        print(f"{name} v{entry.version}: {entry.approved()}")

    title(4, "Request path")
    for review in review_contract(CONTRACT, LAWYER):
        print(f"[{review.type}] {review.verdict}: {review.clause}")
        if review.redline:
            print(f"    redline: {review.redline}\n    precedents: {review.precedents}")

    title(5, "Evals")
    print("Prompt + retrieval:", run_evals())
    stale = run_evals(stale_tuned_model)
    print("Stale fine-tune:   ", stale)

    title(6, "Failure modes")
    for name, outcome in scenarios().items():
        print(f"{name:34} -> {outcome}")

    title(7, "Rollout")
    print("Run a fine-tune test today?", worth_testing(500, 2_000, voice_errors_remain=False))
    print("At 6,000 contracts with the edits?", worth_testing(2_000, 6_000, False))
    shipped = Router().enable("liability", stale_tuned_model, stale, seconds_saved=60)
    print("Ship the stale fine-tune?", shipped)


if __name__ == "__main__":
    main()
