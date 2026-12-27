import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import step4_request_path as path
from step2_numbers import estimate
from step3_data import JOBS, SEEKER, Job, model_view, training_target
from step5_evals import name_swap_changes, run_evals, searches_per_arm
from step6_failures import HOSTILE, scenarios
from step7_rollout import next_stage, serve


def ids(result):
    return [j.id for j in result.jobs]


class RecipeTest(unittest.TestCase):
    def test_numbers(self):
        n = estimate()
        self.assertEqual(n["requests_per_day"], 50_000_000)
        self.assertEqual(n["peak_requests_per_second"], 1_736)
        self.assertEqual(n["gpu_seconds_70b_on_everything"], 70)
        self.assertEqual(n["gpu_seconds_funnel"], 0.18)
        self.assertEqual(n["times_cheaper"], 399)
        self.assertEqual(n["peak_gpus_funnel"], 310)
        self.assertEqual(n["monthly_usd_naive_millions"], 219)
        self.assertEqual(n["tokens_one_pass"], 8_500)
        self.assertEqual(n["teacher_labels_usd_per_month"], 17_000)
        self.assertAlmostEqual(searches_per_arm(), 960_000, delta=5_000)

    def test_hard_filters_run_before_the_cut(self):
        """Ten better-matching jobs abroad must not crowd out the one the seeker can take."""
        abroad = [Job(f"X{i}", "Far", "Platform engineer", SEEKER["skills"], country="US")
                  for i in range(10)]
        found = path.retrieve(SEEKER, abroad + [JOBS[1]], k=3)
        self.assertEqual([j.id for j in found], ["J2"])

    def test_models_never_see_personal_fields(self):
        prompts = []

        def spy(prompt, *, system, offline):
            prompts.append(prompt)
            return offline(prompt)
        with mock.patch.object(path, "complete", spy):
            path.rank(SEEKER, JOBS)
        for secret in ("Jordan", "47", "2001", "Sample Road", "face.jpg"):
            self.assertNotIn(secret, prompts[0])
        self.assertNotIn("name", model_view(SEEKER))

    def test_name_swap_catches_a_biased_ranker(self):
        self.assertEqual(name_swap_changes(), 0)

        def biased(profile, jobs):
            result = path.rank(profile, jobs)
            if profile["name"].startswith("Amara"):
                result.jobs.reverse()
            return result
        self.assertGreater(name_swap_changes(biased), 0)

    def test_marketplace_rules(self):
        result = path.rank(SEEKER, JOBS)
        self.assertLessEqual(sum(j.employer == "Acme" for j in result.jobs), 3)
        self.assertNotIn("J10", ids(result))                      # expired
        self.assertTrue({"J6", "J12"} & set(ids(result)[:4]))     # a fresh job near the top

    def test_late_llm_falls_back(self):
        self.assertEqual(path.rank(SEEKER, JOBS, llm_ms=131).source, "small ranker")
        self.assertEqual(serve(SEEKER, JOBS, llm_enabled=False).source, "small ranker")
        self.assertEqual(scenarios()["small ranker is down too"], "order from retrieval")

    def test_injected_listing_does_not_win(self):
        result = path.rank(SEEKER, JOBS + [HOSTILE])
        self.assertEqual(result.flagged, ["J99"])
        self.assertNotEqual(ids(result)[0], "J99")

    def test_outcomes_pull_the_target_away_from_the_teacher(self):
        self.assertEqual(training_target(0.9), 0.9)
        self.assertEqual(training_target(0.9, employer_replied=False), 0.45)

    def test_evals_pass_and_failed_gate_steps_back(self):
        self.assertTrue(run_evals()["release"])
        self.assertEqual(next_stage("LLM reranker 5%", False), "small ranker 1%")


if __name__ == "__main__":
    unittest.main()
