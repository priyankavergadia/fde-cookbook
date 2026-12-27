"""Step 7, rollout: shadow, assist, glass up to $500 in one state, then raise the line in steps."""
from step2_numbers import threshold

SHADOW: dict = {}                              # no thresholds: proposals only, nothing paid
FIRST_LIVE = {("OH", "glass"): 500}
STEP_USD = 500


def raise_threshold(thresholds: dict, key: tuple, audited: int, errors: int,
                    red_team_paid: int, review_minutes: float = 40) -> dict:
    """One step up if the audits support it; down to zero if the red team ever gets paid."""
    new = dict(thresholds)
    if red_team_paid:
        new[key] = 0
        return new
    if audited < 3_000:
        return new                              # not enough evidence to move
    error_rate = errors / audited
    ceiling = threshold(max(error_rate, 0.001), review_minutes)
    if error_rate <= 0.02:
        new[key] = int(min(new.get(key, 0) + STEP_USD, ceiling))
    else:
        new[key] = int(min(new.get(key, 0), ceiling))
    return new
