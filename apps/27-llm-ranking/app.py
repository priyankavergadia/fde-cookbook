#!/usr/bin/env python3
"""Recipe 27: job ranking with an LLM in the ranking path. Runs all seven steps."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # for common/

from step1_clarify import REQUIREMENTS
from step2_numbers import estimate
from step3_data import JOBS, SEEKER, model_view, teacher_grade, training_target
from step4_request_path import rank
from step5_evals import exposure_ratio, run_evals, searches_per_arm
from step6_failures import scenarios
from step7_rollout import gate, next_stage


def title(n, name):
    print(f"\n=== Step {n}: {name} " + "=" * (50 - len(name)))


def main():
    title(1, "Clarify")
    print("Task:", REQUIREMENTS.side)
    print("Good:", REQUIREMENTS.good_means)

    title(2, "Numbers")
    for key, value in estimate().items():
        print(f"{key:34} {value:,}")

    title(3, "Data")
    print("What a model sees:", model_view(SEEKER))
    grade = teacher_grade(SEEKER, JOBS[0])
    print(f"Teacher grade for J1: {grade}; target if the employer never replied: "
          f"{training_target(grade, False)}")

    title(4, "Request path")
    result = rank(SEEKER, JOBS)
    print("Order set by:", result.source)
    for position, job in enumerate(result.jobs, 1):
        print(f"{position:2}. {job.id:4} {job.employer:6} {job.title}")

    title(5, "Evals")
    scores = run_evals()
    print(scores)
    print(f"A/B test needs {searches_per_arm():,} searches per arm")

    title(6, "Failure modes")
    for name, outcome in scenarios().items():
        print(f"{name:36} -> {outcome}")

    title(7, "Rollout")
    ratio = exposure_ratio({"a": 90, "b": 82}, {"a": 100, "b": 100})
    passed = gate(scores, apply_lift=0.02, p99_ms=320, exposure=ratio, cost_ok=True)
    print("Gate passed:", passed, "-> next stage:", next_stage("small ranker 1%", passed))


if __name__ == "__main__":
    main()
