"""Step 2, numbers: support capacity sets the wave size. All inputs are illustrative."""
EMPLOYEES, PILOT_USERS, EMPLOYEES_PER_CHAMPION = 8_000, 20, 50
DAILY_SHARE, QUESTIONS_EACH = 0.40, 4
TOKENS_IN, TOKENS_OUT, USD_IN_PER_M, USD_OUT_PER_M = 4_000, 500, 3.00, 15.00
FIRST_WEEK_TICKETS_PER_1000 = 120        # from the desk's last comparable rollout, not the pilot
PILOT_TICKETS_PER_1000 = 50
STEADY_TICKETS_PER_1000 = 10             # per week, after a user's first week
DESK_TICKETS_PER_WEEK, ESCALATION_SHARE = 300, 0.20
WAVES = [500, 1_500, 2_000, 2_000, 2_000]        # wave 1 includes the pilot users


def max_wave(live: int, first_week_rate: float = FIRST_WEEK_TICKETS_PER_1000) -> int:
    """New users the desk can absorb while still serving those already live."""
    spare = DESK_TICKETS_PER_WEEK - STEADY_TICKETS_PER_1000 * live / 1000
    return int(spare / (first_week_rate / 1000) + 1e-6)


def weekly_load(waves=WAVES) -> list:
    live, load = 0, []
    for i, size in enumerate(waves):
        new = size - (PILOT_USERS if i == 0 else 0)
        load.append(round(new * FIRST_WEEK_TICKETS_PER_1000 / 1000
                          + STEADY_TICKETS_PER_1000 * live / 1000))
        live += size
    return load


def estimate() -> dict:
    questions = int(EMPLOYEES * DAILY_SHARE) * QUESTIONS_EACH
    per_day = questions * (TOKENS_IN * USD_IN_PER_M + TOKENS_OUT * USD_OUT_PER_M) / 1e6
    all_at_once = EMPLOYEES * FIRST_WEEK_TICKETS_PER_1000 // 1000
    return {
        "questions_per_day": questions,
        "model_usd_per_day": round(per_day, 2),
        "model_usd_per_month": round(per_day * 22),
        "champions": EMPLOYEES // EMPLOYEES_PER_CHAMPION,
        "tickets_if_everyone_at_once": all_at_once,
        "times_over_desk_capacity": round(all_at_once / DESK_TICKETS_PER_WEEK, 1),
        "escalations_if_everyone_at_once": round(all_at_once * ESCALATION_SHARE),
        "tickets_predicted_from_pilot": EMPLOYEES * PILOT_TICKETS_PER_1000 // 1000,
        "largest_first_wave": max_wave(0),
        "largest_wave_with_6000_live": max_wave(6_000),
    }
