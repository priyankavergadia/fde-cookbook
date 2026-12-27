"""Step 3, data: the playbook as records, past redlines as precedents, and the edit log. All made up."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    version: int
    limit: int                 # the number this position turns on
    wording: str               # approved text, quoted exactly; {n} is the limit

    def approved(self) -> str:
        return self.wording.format(n=self.limit)


PLAYBOOK = {
    "liability": Entry(3, 12, "Each party's total liability will not exceed the fees paid in the "
                              "previous {n} months."),
    "renewal": Entry(2, 12, "This agreement will renew for successive terms of {n} months unless "
                            "either party gives notice."),
}
KEYWORDS = {"liability": ("liability", "liable"), "renewal": ("renew",)}


@dataclass(frozen=True)
class Precedent:
    id: str
    type: str
    text: str
    redline: str
    playbook_version: int
    matter: str


PRECEDENTS = [
    Precedent("P1", "liability", "liability is unlimited", "cap at 12 months of fees", 3, "general"),
    Precedent("P2", "liability", "liability capped at 36 months", "cap at 6 months of fees", 2, "general"),
    Precedent("P3", "liability", "supplier liability is unlimited", "cap at 12 months, carve out data", 3,
              "walled-merger"),
    Precedent("P4", "renewal", "renews for 36 months", "renew for 12 months", 2, "general"),
]


@dataclass(frozen=True)
class User:
    name: str
    matters: frozenset


LAWYER = User("lawyer", frozenset({"general"}))
DEAL_TEAM = User("deal team", frozenset({"general", "walled-merger"}))


@dataclass(frozen=True)
class Edit:
    clause_id: str
    type: str
    final_text: str
    action: str                # accepted, edited, rejected
    reviewer: str
    seconds_spent: int
    playbook_version: int


MIN_REVIEW_SECONDS = 10


def training_examples(log, playbook=PLAYBOOK) -> list:
    """Only edits a lawyer read, made under today's playbook, that lawyers don't disagree on."""
    usable = [e for e in log
              if e.action in ("accepted", "edited")
              and e.seconds_spent >= MIN_REVIEW_SECONDS
              and e.playbook_version == playbook[e.type].version]
    versions = {}
    for e in usable:
        versions.setdefault(e.clause_id, set()).add(e.final_text)
    return [e for e in usable if len(versions[e.clause_id]) == 1]    # a conflict is a playbook gap
