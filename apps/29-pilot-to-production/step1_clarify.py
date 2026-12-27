"""Step 1, clarify: why the pilot worked, who the real users are, who owns it afterwards."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Requirements:
    task: str = "Take an HR and IT policy assistant from 20 pilot users to 8,000 employees"
    pilot_advantages_that_vanish: tuple = (
        "volunteers", "one language", "laptops only", "the engineer fixing things the same day")
    outcome: str = "fewer how-to tickets to the HR and IT desks"
    must_name_before_launch: tuple = ("owning team", "on-call", "content owner per country",
                                      "next year's budget")
    out_of_scope: tuple = ("booking leave", "password resets", "per-team usage views")


REQUIREMENTS = Requirements()
REGIONS = {"US": "americas", "BR": "americas", "FR": "eu", "DE": "eu", "PL": "eu", "JP": "japan"}
