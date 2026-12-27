"""Step 5, evals: one golden set for every option, plus a test that changes the playbook."""
from dataclasses import replace

from step3_data import LAWYER, PLAYBOOK
from step4_request_path import prompted_model, review_clause

# (clause, must a lawyer's attention be drawn to it?)
GOLDEN_SET = [
    ("The supplier's liability is unlimited.", True),
    ("Liability is capped at fees paid in the previous 36 months.", True),
    ("Liability is capped at fees paid in the previous 12 months.", False),
    ("This agreement will renew for 36 months.", True),
    ("This agreement will renew for 12 months.", False),
]


def playbook_change_passes(model=prompted_model) -> bool:
    """Raise the liability cap to 24 months in a copy. The redline must follow."""
    changed = {**PLAYBOOK, "liability": replace(PLAYBOOK["liability"], limit=24, version=4)}
    result = review_clause("The supplier's liability is unlimited.", LAWYER, changed, model)
    return result.verdict == "change" and "24 months" in result.redline


def run_evals(model=prompted_model) -> dict:
    results = [(must_flag, review_clause(c, LAWYER, model=model)) for c, must_flag in GOLDEN_SET]
    right = sum((r.verdict != "acceptable") == must_flag for must_flag, r in results)
    missed = sum(must_flag and r.verdict == "acceptable" for must_flag, r in results)
    scores = {"accuracy": right / len(results), "must_flag_let_through": missed,
              "follows_playbook_change": playbook_change_passes(model)}
    scores["release"] = (scores["accuracy"] >= 0.9 and missed == 0
                         and scores["follows_playbook_change"])
    return scores
