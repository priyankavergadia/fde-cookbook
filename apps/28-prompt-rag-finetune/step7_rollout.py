"""Step 7, rollout: ship prompt and retrieval first; fine-tune one clause type only if earned."""
from step2_numbers import EDITS_NEEDED_PER_TYPE, breakeven_contracts, seconds_to_pay_off
from step4_request_path import prompted_model

SCHEDULE = ["weeks 1-2: playbook and prompt", "weeks 3-6: retrieval in shadow on NDAs",
            "month 2: live, every edit logged", "month 4: fine-tune test, only if earned"]


def worth_testing(clean_edits: int, contracts_per_month: int, voice_errors_remain: bool) -> bool:
    enough_data = clean_edits >= EDITS_NEEDED_PER_TYPE
    a_reason = contracts_per_month > breakeven_contracts() or voice_errors_remain
    return enough_data and a_reason


def may_ship(evals: dict, seconds_saved: float) -> bool:
    return evals["release"] and seconds_saved > seconds_to_pay_off()


class Router:
    """One switch per clause type, so a fine-tune can be turned off without a release."""

    def __init__(self):
        self.tuned = {}

    def enable(self, clause_type, model, evals, seconds_saved) -> bool:
        if may_ship(evals, seconds_saved):
            self.tuned[clause_type] = model
        return clause_type in self.tuned

    def model_for(self, clause_type):
        return self.tuned.get(clause_type, prompted_model)

    def roll_back(self, clause_type):
        self.tuned.pop(clause_type, None)
