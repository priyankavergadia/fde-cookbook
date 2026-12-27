"""Step 6, failure modes: old positions, walled precedents, hidden clauses, rubber stamps."""
from common.llm import ModelDown
from step3_data import LAWYER, Edit, training_examples
from step4_request_path import review_clause, review_contract
from step5_evals import playbook_change_passes


def stale_tuned_model(clause, entry, precedents) -> dict:
    """A fine-tune that memorised last year's cap and ignores the entry it is given."""
    return {"verdict": "change", "comment": "Aligned with our standard.",
            "redline": "Each party's total liability will not exceed the fees paid in the "
                       "previous 12 months."}


def down(*_):
    raise ModelDown("timeout")


def scenarios() -> dict:
    clause = "The supplier's liability is unlimited."
    schedule = review_contract(clause + "\nSchedule 4: the Customer holds the Supplier harmless.", LAWYER)
    log = [Edit("c1", "liability", "cap at 12", "accepted", "ana", 2, 3),      # not read
           Edit("c2", "liability", "cap at 12", "edited", "ana", 90, 3),
           Edit("c2", "liability", "cap at 18", "edited", "ben", 80, 3),       # they disagree
           Edit("c3", "liability", "cap at 12", "edited", "ben", 60, 3)]
    return {
        "model remembers an old cap": f"passes playbook change: {playbook_change_passes(stale_tuned_model)}",
        "precedent behind an ethical wall": f"lawyer sees only {review_clause(clause, LAWYER).precedents}",
        "clause hidden in a schedule": f"marked {schedule[1].verdict}",
        "model is down": review_clause(clause, LAWYER, model=down).verdict,
        "rubber stamps and disagreements": f"{len(training_examples(log))} of {len(log)} edits usable",
    }
