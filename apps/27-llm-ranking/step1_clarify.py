"""Step 1, clarify: rank jobs for seekers, judged on applications employers reply to."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Requirements:
    side: str = "rank jobs for job seekers"
    good_means: str = "a qualified application: one the employer replies to"
    results_per_page: int = 25
    p99_latency_ms: int = 400
    hard_filters: tuple = ("location or remote", "work authorization")   # never preferences
    out_of_scope: tuple = ("ranking candidates for recruiters", "written reasons per result")


REQUIREMENTS = Requirements()

# The only profile fields any model may read. Anything not listed is dropped.
MODEL_FIELDS = ("skills", "title", "years_experience")
