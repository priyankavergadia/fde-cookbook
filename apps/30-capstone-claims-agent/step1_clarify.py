"""Step 1, clarify: what is in scope, what the system may do alone, and who owns the line."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Requirements:
    task: str = "Settle personal auto physical damage claims"
    in_scope: tuple = ("glass", "collision", "towing")
    may_pay_alone: str = "small claims that pass every check"
    may_deny: bool = False                       # a person decides every denial
    threshold_owner: str = "VP of claims"
    out_of_scope: tuple = ("injury", "total loss", "disputed liability", "commercial")


REQUIREMENTS = Requirements()
