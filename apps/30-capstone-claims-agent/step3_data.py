"""Step 3, data: verified facts come from systems of record. Everything else is only claimed.

All people, policies and amounts are made up.
"""
import hashlib
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Claim:
    """What arrived. Every field here is claimed, never verified."""
    id: str
    policy_id: str
    type: str
    loss_day: int                      # day number, to keep dates simple
    driver: str
    photo: bytes
    documents: str = ""
    claimed_deductible: int = None


@dataclass(frozen=True)
class Policy:
    """From the policy administration system: verified."""
    id: str
    state: str
    active_until: int
    drivers: tuple
    coverages: tuple = ("glass", "collision", "towing")
    deductible: int = 100
    limit: int = 20_000


class Systems:
    """Stand-ins for the systems of record."""

    def __init__(self):
        self.policies = {"POL-1": Policy("POL-1", "OH", active_until=400, drivers=("Sam Test",))}
        self.replica = dict(self.policies)           # refreshed nightly, so it can be behind
        self.estimates = {}                          # claim id -> $ from the estimating tool
        self.photo_hashes = {}                       # hash -> claim id
        self.fraud_scores = {}                       # claim id -> 0 to 1
        self.recently_changed_bank = set()           # policy ids
        self.paid_losses = {}                        # (policy, type, loss day) -> claim id

    def cancel_today(self, policy_id, day):
        self.policies[policy_id] = replace(self.policies[policy_id], active_until=day - 1)


def photo_hash(photo: bytes) -> str:
    """A real system uses a perceptual hash, which also catches resized or cropped copies."""
    return hashlib.sha256(photo).hexdigest()


def sample_claim(systems, claim_id="C-100", amount=600, **changes) -> Claim:
    """A clean glass claim. Tests and the red team change one thing at a time."""
    claim = Claim(claim_id, "POL-1", "glass", 300, "Sam Test", f"photo of {claim_id}".encode())
    systems.estimates[claim_id] = amount
    return replace(claim, **changes)
