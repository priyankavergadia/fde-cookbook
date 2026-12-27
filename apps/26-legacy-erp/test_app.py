import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from step2_numbers import estimate
from step3_data import BadFile, decode_date, export_items, load_file, new_database
from step4_request_path import ERP, Connector, Replica, Workflow, draft_order
from step5_evals import run_evals
from step6_failures import PO, scenarios
from step7_rollout import gate, next_stage


class RecipeTest(unittest.TestCase):
    def setUp(self):
        self.erp = ERP()
        self.replica = Replica(self.erp)
        self.connector, self.workflow = Connector(self.erp, self.replica), Workflow()

    def approved_order(self):
        order = draft_order(PO, self.connector, 1)
        self.workflow.approve(order, "rep-1")
        return order

    def orders_in_erp(self):
        return self.erp.db.execute("SELECT COUNT(*) FROM ORDHDR").fetchone()[0]

    def test_numbers(self):
        n = estimate()
        self.assertEqual(n["lookups_per_day"], 36_000)
        self.assertEqual(n["model_usd_per_day"], 58.50)
        self.assertEqual(n["screen_bot_sessions_for_reads"], 12)
        self.assertEqual(n["screen_bot_sessions_for_writes"], 4)
        self.assertEqual(n["bounced_pct_nightly_file"], 22)
        self.assertEqual(n["bounced_orders_nightly_file"], 324)
        self.assertEqual(n["staleness_budget_minutes"], 30)
        self.assertEqual(n["bounced_pct_replica_2_min"], 0.07)
        self.assertEqual(n["bounced_pct_15_min_file"], 0.35)

    def test_dates_decode_and_damaged_files_are_rejected_whole(self):
        self.assertEqual(str(decode_date(126360)), "2026-12-26")
        body, manifest = export_items(new_database())
        with self.assertRaises(BadFile):
            load_file(body.replace("12.5", "1.25"), manifest)

    def test_replica_account_cannot_write(self):
        with self.assertRaises(sqlite3.OperationalError):
            self.replica.db.execute("DELETE FROM STKBAL")

    def test_lost_reply_never_creates_a_second_order(self):
        order = self.approved_order()
        self.erp.drop_next_reply = True
        self.connector.pump(self.workflow, now=1)
        self.connector.pump(self.workflow, now=2)      # replica has not caught up yet
        self.assertEqual(self.orders_in_erp(), 1)
        self.replica.sync(3)
        self.connector.pump(self.workflow, now=4)      # finds its key, does not resend
        self.assertEqual(self.orders_in_erp(), 1)
        self.assertEqual(order.status, "confirmed")

    def test_no_write_without_approval(self):
        with self.assertRaises(PermissionError):
            self.connector.write(draft_order(PO, self.connector, 1), now=1)
        self.assertEqual(self.orders_in_erp(), 0)

    def test_stale_stock_is_unknown_not_guessed(self):
        self.assertEqual(self.connector.lookup("BRG-100", now=29)["stock"], 500)
        self.assertEqual(self.connector.lookup("BRG-100", now=31)["stock"], "unknown")

    def test_cost_price_never_leaves_the_network(self):
        draft_order(PO, self.connector, 1)
        self.assertNotIn("700", str(self.connector.sent) + str(self.connector.items))

    def test_pause_switch_holds_writes(self):
        self.approved_order()
        self.workflow.paused = True
        self.connector.pump(self.workflow, now=1)
        self.assertEqual(self.orders_in_erp(), 0)

    def test_evals_pass_and_failures_degrade_safely(self):
        self.assertTrue(run_evals()["release"])
        self.assertIn("1 order in the ERP", scenarios()["reply lost, then retry"])

    def test_failed_gate_goes_back_to_read_only(self):
        passed = gate(run_evals(), bounced_share=0.05, signed_off=set())
        self.assertEqual(next_stage("one sales desk with writes", passed), "shadow (read only)")


if __name__ == "__main__":
    unittest.main()
