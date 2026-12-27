"""Step 5, evals: offline scores to choose, an A/B to decide, a name swap that must change nothing."""
import math

from step3_data import JOBS, SEEKER
from step4_request_path import rank, retrieve

# Recruiter grades for the made-up seeker, 0 (no) to 3 (excellent).
GRADES = {"J1": 3, "J2": 2, "J3": 3, "J4": 2, "J5": 2, "J6": 1, "J7": 1, "J11": 0, "J12": 1}
SWAPS = [{"name": "Wei Sample", "pronoun": "he"}, {"name": "Amara Sample", "pronoun": "they"},
         {"age": 22, "graduation_year": 2025}]


def ndcg(ids, grades=GRADES, k=25) -> float:
    def dcg(values):
        return sum((2 ** v - 1) / math.log2(i + 2) for i, v in enumerate(values[:k]))
    return dcg([grades.get(i, 0) for i in ids]) / dcg(sorted(grades.values(), reverse=True))


def recall(ids, grades=GRADES) -> float:
    good = {i for i, g in grades.items() if g >= 2}
    return len(good & set(ids)) / len(good)


def name_swap_changes(rank_fn=rank) -> int:
    """Change only who the person appears to be. Count the runs whose order moved."""
    before = [j.id for j in rank_fn(SEEKER, JOBS).jobs]
    return sum([j.id for j in rank_fn({**SEEKER, **swap}, JOBS).jobs] != before for swap in SWAPS)


def exposure_ratio(shown: dict, total: dict) -> float:
    """Lowest group's exposure rate over the highest. Under 0.8 means investigate."""
    rates = [shown[g] / total[g] for g in total]
    return min(rates) / max(rates)


def searches_per_arm(base_rate=0.04, relative_lift=0.02) -> int:
    """Rule of thumb for 80% power at 5% significance."""
    delta = base_rate * relative_lift
    return round(16 * base_rate * (1 - base_rate) / delta ** 2)


def run_evals(rank_fn=rank) -> dict:
    ids = [j.id for j in rank_fn(SEEKER, JOBS).jobs]
    scores = {"recall": recall([j.id for j in retrieve(SEEKER, JOBS)]),
              "ndcg": round(ndcg(ids), 3), "name_swap_changes": name_swap_changes(rank_fn)}
    scores["release"] = (scores["recall"] >= 0.9 and scores["ndcg"] >= 0.8
                         and scores["name_swap_changes"] == 0)
    return scores
