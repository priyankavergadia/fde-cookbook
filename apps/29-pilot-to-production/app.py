#!/usr/bin/env python3
"""Recipe 29: take a pilot from 20 users to 8,000 in six countries. Runs all seven steps."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # for common/

from step1_clarify import REQUIREMENTS
from step2_numbers import WAVES, estimate, weekly_load
from step3_data import User, telemetry
from step4_request_path import Service
from step5_evals import run_evals
from step6_failures import scenarios
from step7_rollout import gate, next_wave_size, open_wave, ready_to_hand_over


def title(n, name):
    print(f"\n=== Step {n}: {name} " + "=" * (50 - len(name)))


def main():
    title(1, "Clarify")
    print("Task:", REQUIREMENTS.task)
    print("Gone at scale:", ", ".join(REQUIREMENTS.pilot_advantages_that_vanish))

    title(2, "Numbers")
    for key, value in estimate().items():
        print(f"{key:34} {value:,}")
    print("Waves:           ", WAVES)
    print("Tickets per wave:", weekly_load())

    title(3, "Data")
    events = [{"user": f"emp-{i}", "site": "lyon", "topic": "overtime"} for i in range(14)]
    events.append({"user": "emp-99", "site": "tiny-office", "topic": "sick leave"})
    print("Leaves the region:", telemetry(events), "(the one-person site is withheld)")

    title(4, "Request path")
    service = Service()
    open_wave(service, [("FR", "lyon"), ("US", "austin")])
    for user in (User("a", "FR", site="lyon"), User("b", "US", site="austin"), User("c", "DE", site="ulm")):
        reply = service.ask(user, "parental leave")
        print(f"{user.country}: {reply.text}  {reply.region}")

    title(5, "Evals")
    scores = run_evals()
    print(scores)

    title(6, "Failure modes")
    for name, outcome in scenarios().items():
        print(f"{name:28} -> {outcome}")

    title(7, "Rollout")
    for rate in (60, 120, 200):
        passed = gate(scores, tickets_last_week=58, measured_rate=rate, week4_return=0.62)
        print(f"Wave 1 measured {rate} tickets per 1,000: next wave = {next_wave_size(1, 500, rate, passed):,}")
    print("Still needed before hand-over:", ready_to_hand_over({"one rollback drill"}))


if __name__ == "__main__":
    main()
