"""Step 2, numbers: load, model cost, and how stale stock may be. All inputs are illustrative."""
import math

ORDERS_PER_DAY, LINES_PER_ORDER, LOOKUPS_PER_LINE = 1_500, 8, 3
TOKENS_IN, TOKENS_OUT = 7_000, 1_200
PRICE_IN_PER_M, PRICE_OUT_PER_M = 3.00, 15.00     # example prices
SCREEN_LOOKUP_SECONDS, SCREEN_ENTRY_SECONDS, BUSINESS_HOURS = 12, 90, 10
DAILY_FLIP_SHARE = 0.06                           # items that go in or out of stock in a day
BOUNCE_BUDGET = 0.01                              # at most 1% of orders may bounce
REWORK_MINUTES = 6


def bounce_share(stale_hours: float) -> float:
    """Chance an order has at least one line with a wrong stock answer."""
    wrong_line = DAILY_FLIP_SHARE * stale_hours / 24
    return 1 - (1 - wrong_line) ** LINES_PER_ORDER


def staleness_budget_minutes() -> float:
    wrong_line = 1 - (1 - BOUNCE_BUDGET) ** (1 / LINES_PER_ORDER)
    return wrong_line * 24 * 60 / DAILY_FLIP_SHARE


def estimate() -> dict:
    lookups = ORDERS_PER_DAY * LINES_PER_ORDER * LOOKUPS_PER_LINE
    model_day = ORDERS_PER_DAY * (TOKENS_IN * PRICE_IN_PER_M + TOKENS_OUT * PRICE_OUT_PER_M) / 1e6
    return {
        "lookups_per_day": lookups,
        "model_usd_per_day": round(model_day, 2),
        "screen_bot_sessions_for_reads": math.ceil(lookups * SCREEN_LOOKUP_SECONDS / 3600 / BUSINESS_HOURS),
        "screen_bot_sessions_for_writes": math.ceil(
            ORDERS_PER_DAY * SCREEN_ENTRY_SECONDS / 3600 / BUSINESS_HOURS),
        "bounced_pct_nightly_file": round(bounce_share(12) * 100),
        "bounced_orders_nightly_file": round(ORDERS_PER_DAY * bounce_share(12)),
        "rep_hours_lost_per_day": round(ORDERS_PER_DAY * bounce_share(12) * REWORK_MINUTES / 60),
        "staleness_budget_minutes": round(staleness_budget_minutes()),
        "bounced_pct_replica_2_min": round(bounce_share(2 / 60) * 100, 2),
        "bounced_pct_15_min_file": round(bounce_share(10.5 / 60) * 100, 2),   # 10.5 min old on average
    }
