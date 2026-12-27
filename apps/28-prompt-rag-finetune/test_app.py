import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from step2_numbers import estimate, monthly
from step3_data import DEAL_TEAM, LAWYER
from step4_request_path import prompted_model, review_clause, review_contract
from step5_evals import playbook_change_passes, run_evals
from step6_failures import down, scenarios, stale_tuned_model
from step7_rollout import Router, worth_testing

CLAUSE = "The supplier's liability is unlimited."


class RecipeTest(unittest.TestCase):
    def test_numbers(self):
        n = estimate()
        self.assertEqual(n["large_usd_per_contract"], 1.60)
        self.assertEqual(n["large_usd_per_month"], 3_200)
        self.assertEqual(n["tuned_usd_per_month"], 7_050)
        self.assertEqual(n["breakeven_contracts_per_month"], 4_450)
        self.assertEqual(n["breakeven_without_hosting_fee"], 3_300)
        self.assertEqual(n["seconds_saved_per_review_to_pay"], 28)
        self.assertEqual(n["months_to_enough_edits"], 4)
        self.assertLess(monthly(6_000, tuned=True), monthly(6_000, tuned=False))

    def test_walled_and_outdated_precedents_stay_in_the_search(self):
        self.assertEqual(review_clause(CLAUSE, LAWYER).precedents, ["P1"])   # not P2 (old), P3 (walled)
        self.assertIn("P3", review_clause(CLAUSE, DEAL_TEAM).precedents)

    def test_old_number_never_reaches_the_lawyer(self):
        wrong = lambda *_: {"verdict": "change", "comment": "", "redline":
                            "Each party's total liability will not exceed the fees paid in the "
                            "previous 36 months."}
        result = review_clause(CLAUSE, LAWYER, model=wrong)
        self.assertEqual(result.verdict, "not reviewed by AI")
        self.assertEqual(result.redline, "")

    def test_model_cannot_accept_a_broken_rule(self):
        fooled = lambda *_: {"verdict": "acceptable", "redline": "", "comment": ""}
        self.assertNotEqual(review_clause(CLAUSE, LAWYER, model=fooled).verdict, "acceptable")

    def test_banned_wording_gets_one_retry(self):
        calls = []

        def second_time_right(clause, entry, precedents):
            calls.append(1)
            draft = prompted_model(clause, entry, precedents)
            if len(calls) == 1:
                draft["comment"] = "We shall use best efforts."
            return draft
        self.assertEqual(review_clause(CLAUSE, LAWYER, model=second_time_right).verdict, "change")
        self.assertEqual(len(calls), 2)

    def test_stale_model_fails_the_playbook_change_test(self):
        self.assertTrue(playbook_change_passes())
        self.assertFalse(playbook_change_passes(stale_tuned_model))

    def test_every_paragraph_comes_back(self):
        results = review_contract(CLAUSE + "\nMiscellaneous wording.", LAWYER)
        self.assertEqual([r.verdict for r in results], ["change", "unclassified"])

    def test_outage_gives_the_checklist(self):
        self.assertIn("Checklist", review_clause(CLAUSE, LAWYER, model=down).comment)

    def test_unread_and_disputed_edits_are_not_training_data(self):
        self.assertEqual(scenarios()["rubber stamps and disagreements"], "1 of 4 edits usable")

    def test_fine_tune_must_be_earned(self):
        self.assertTrue(run_evals()["release"])
        self.assertFalse(worth_testing(500, 6_000, True))        # not enough edits
        self.assertFalse(worth_testing(2_000, 2_000, False))     # no reason to
        self.assertTrue(worth_testing(2_000, 6_000, False))
        router = Router()
        self.assertFalse(router.enable("liability", stale_tuned_model,
                                       run_evals(stale_tuned_model), 60))
        self.assertIs(router.model_for("liability"), prompted_model)


if __name__ == "__main__":
    unittest.main()
