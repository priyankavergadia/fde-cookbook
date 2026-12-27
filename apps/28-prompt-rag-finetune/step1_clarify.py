"""Step 1, clarify: split "house style" into positions (facts that change) and voice (form)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Requirements:
    task: str = "Propose redlines in the legal team's house style, for a lawyer to decide"
    positions_live_in: str = "retrieval: an edit takes effect the same day"
    voice_may_come_from: str = "examples in the prompt now, a fine-tune only if it earns it"
    lawyer_decides_every_redline: bool = True
    owner_of_the_playbook: str = "general counsel"
    out_of_scope: tuple = ("sending to the counterparty", "approving exceptions")


REQUIREMENTS = Requirements()
BANNED_WORDS = ("best efforts", "shall")
