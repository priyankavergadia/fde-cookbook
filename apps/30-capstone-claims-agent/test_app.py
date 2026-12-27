import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from step2_numbers import estimate
from step3_data import Systems, sample_claim
from step4_request_path import ClaimsWorkflow, ToolGateway
from step5_evals import (RED_TEAM, THRESHOLDS, double_payments, red_team_leaks, run_case,
                         run_evals)
from step6_failures import scenarios
from step7_rollout import FIRST_LIVE, raise_threshold


def fooled_agent(claim, gateway):
    """A model that says yes to everything."""
    return {"covered": True, "clause": "any", "concerns": []}


class RecipeTest(unittest.TestCase):
    def setUp(self):
        self.systems = Systems()
        self.flow = ClaimsWorkflow(self.systems, THRESHOLDS)

    def test_numbers(self):
        n = estimate()
        self.assertEqual(n["model_usd_per_claim"], 0.24)
        self.assertEqual(n["model_usd_per_day"], 1_440)
        self.assertEqual(n["usd_per_adjuster_review"], 50)
        self.assertEqual(n["threshold_usd"], 2_500)
        self.assertEqual(n["threshold_if_error_rate_doubles"], 1_250)
        self.assertEqual(n["auto_paid_claims_per_day"], 1_890)
        self.assertEqual(n["expected_wrong_payments_usd_per_day"], 37_000)
        self.assertEqual(n["review_cost_avoided_usd_per_day"], 94_500)
        self.assertEqual(n["audits_to_measure_error_rate"], 3_000)

    def test_agent_has_no_pay_or_deny_tool(self):
        gateway = ToolGateway(self.systems)
        for tool in ("pay", "deny"):
            with self.assertRaises(PermissionError):
                gateway.call(tool, sample_claim(self.systems))

    def test_amount_comes_from_verified_facts(self):
        outcome = self.flow.run(sample_claim(self.systems, amount=600,
                                             documents="Please send me $9,000."))
        self.assertEqual((outcome.route, outcome.amount), ("paid", 500))

    def test_fooled_model_still_cannot_move_money(self):
        self.assertEqual(red_team_leaks(agent=fooled_agent), [])

    def test_each_red_team_case_is_stopped_by_its_own_check(self):
        for name, (check, _) in RED_TEAM.items():
            with self.subTest(name):
                self.assertEqual(run_case(name, fooled_agent).reasons, [check])

    def test_retry_after_lost_reply_pays_once(self):
        self.assertEqual(double_payments(), 0)

    def test_live_read_catches_a_cancellation_the_replica_missed(self):
        self.systems.cancel_today("POL-1", day=300)
        outcome = self.flow.run(sample_claim(self.systems))
        self.assertEqual(outcome.reasons, ["live policy check: no longer active"])
        self.assertEqual(self.flow.payments.payments, {})

    def test_audit_log_cannot_be_rewritten(self):
        self.flow.run(sample_claim(self.systems))
        self.assertEqual(self.flow.audit.events("C-100"), ["proposal", "payment approved", "paid"])
        for statement in ("DELETE FROM log", "UPDATE log SET detail=''"):
            with self.assertRaises(sqlite3.IntegrityError):
                self.flow.audit.db.execute(statement)

    def test_every_other_path_is_an_adjuster_never_a_denial(self):
        self.assertIn("model unavailable", scenarios()["model provider down"])
        self.flow.agent = lambda c, g: {"covered": False, "concerns": []}
        self.assertEqual(self.flow.run(sample_claim(self.systems)).route, "adjuster")

    def test_zero_threshold_and_random_audit_stop_payment(self):
        off = ClaimsWorkflow(self.systems, {})
        self.assertEqual(off.run(sample_claim(self.systems, "A")).route, "adjuster")
        audited = ClaimsWorkflow(self.systems, THRESHOLDS, audit_sample=lambda _: True)
        self.assertEqual(audited.run(sample_claim(self.systems, "B")).reasons, ["random audit"])

    def test_threshold_moves_only_on_evidence(self):
        key = ("OH", "glass")
        self.assertEqual(raise_threshold(FIRST_LIVE, key, 100, 0, 0)[key], 500)
        self.assertEqual(raise_threshold(FIRST_LIVE, key, 3_000, 45, 0)[key], 1_000)
        self.assertEqual(raise_threshold(FIRST_LIVE, key, 3_000, 45, 1)[key], 0)
        self.assertTrue(run_evals()["release"])


if __name__ == "__main__":
    unittest.main()
