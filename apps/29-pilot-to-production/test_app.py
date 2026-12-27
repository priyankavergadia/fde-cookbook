import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from step2_numbers import WAVES, estimate, max_wave, weekly_load
from step3_data import User, telemetry
from step4_request_path import OLD_HELP_PAGE, Service
from step5_evals import run_evals
from step6_failures import scenarios
from step7_rollout import HANDOVER_CRITERIA, gate, next_wave_size, open_wave, ready_to_hand_over


class RecipeTest(unittest.TestCase):
    def setUp(self):
        self.service = Service()
        open_wave(self.service, [("FR", "lyon"), ("US", "austin"), ("DE", "ulm")])

    def test_numbers(self):
        n = estimate()
        self.assertEqual(n["questions_per_day"], 12_800)
        self.assertEqual(n["model_usd_per_day"], 249.60)
        self.assertEqual(n["champions"], 160)
        self.assertEqual(n["tickets_if_everyone_at_once"], 960)
        self.assertEqual(n["times_over_desk_capacity"], 3.2)
        self.assertEqual(n["largest_first_wave"], 2_500)
        self.assertEqual(n["largest_wave_with_6000_live"], 2_000)
        self.assertEqual(weekly_load(), [58, 185, 260, 280, 300])

    def test_every_planned_wave_fits_the_desk(self):
        for i, size in enumerate(WAVES):
            self.assertLessEqual(size, max_wave(sum(WAVES[:i])))

    def test_each_country_gets_only_its_own_policy(self):
        french = self.service.ask(User("a", "FR", site="lyon"), "parental leave")
        american = self.service.ask(User("b", "US", site="austin"), "parental leave")
        self.assertEqual((french.doc, french.region), ("FR-LEAVE", "eu"))
        self.assertEqual((american.doc, american.region), ("US-LEAVE", "americas"))
        # no German parental leave document: another EU country's must not stand in
        self.assertEqual(self.service.ask(User("d", "DE", site="ulm"), "parental leave").doc, "")
        # a plant-only German rule stays hidden from office staff
        self.assertEqual(self.service.ask(User("c", "DE", "office", "ulm"), "overtime").doc, "")

    def test_missing_country_fails_closed(self):
        reply = self.service.ask(User("a", "", site="lyon"), "parental leave")
        self.assertEqual(reply.doc, "")
        self.assertTrue(reply.ticket)

    def test_flag_kill_switch_and_rollback(self):
        waiting = User("a", "FR", site="paris")
        self.assertEqual(self.service.ask(waiting, "parental leave").text, OLD_HELP_PAGE)
        eu = self.service.regions["eu"]
        eu.on = False
        self.assertEqual(self.service.ask(User("a", "FR", site="lyon"), "parental leave").text,
                         OLD_HELP_PAGE)
        eu.release("v2")
        eu.roll_back()
        self.assertEqual(eu.versions, ["v1"])

    def test_logs_stay_in_region_and_telemetry_has_no_people(self):
        self.service.ask(User("emp-1", "FR", site="lyon"), "parental leave")
        self.assertEqual(len(self.service.regions["eu"].log), 1)
        self.assertEqual(self.service.regions["americas"].log, [])
        self.assertEqual(telemetry(self.service.regions["eu"].log), [])    # group under 10
        events = [{"user": f"emp-{i}", "site": "lyon", "topic": "pay"} for i in range(10)]
        self.assertNotIn("emp-", str(telemetry(events)))

    def test_expired_policy_and_outage(self):
        results = scenarios()
        self.assertIn("missing document", results["policy past its review date"])
        self.assertEqual(results["model is down"], "model unavailable")

    def test_ticket_flood_pauses_the_next_wave(self):
        scores = run_evals()
        self.assertTrue(scores["release"])
        flood = gate(scores, 150, measured_rate=200, week4_return=0.6)
        self.assertEqual(next_wave_size(1, 500, 200, flood), 0)
        calm = gate(scores, 58, measured_rate=100, week4_return=0.6)
        self.assertEqual(next_wave_size(1, 500, 100, calm), 1_800)
        self.assertEqual(next_wave_size(1, 500, 60, calm), 3_000)

    def test_hand_over_needs_every_criterion(self):
        self.assertEqual(len(ready_to_hand_over(set())), 4)
        self.assertEqual(ready_to_hand_over(set(HANDOVER_CRITERIA)), [])


if __name__ == "__main__":
    unittest.main()
