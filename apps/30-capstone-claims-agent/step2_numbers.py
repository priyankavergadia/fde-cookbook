"""Step 2, numbers: the auto-approve threshold is review cost over error rate. Inputs are illustrative."""
CLAIMS_PER_DAY = 6_000
TOKENS_IN, TOKENS_OUT, USD_IN_PER_M, USD_OUT_PER_M = 60_000, 4_000, 3.00, 15.00
REVIEW_MINUTES, ADJUSTER_USD_PER_HOUR = 40, 75
ERROR_RATE = 0.02                   # payments that should not have been made, after all checks
PASS_RATE = 0.70                    # share of small claims that clear every check
AMOUNTS = [(0.15, 300), (0.12, 750), (0.18, 1_700), (0.20, 3_600), (0.35, 12_000)]   # (share, $)


def review_cost(minutes: float = REVIEW_MINUTES) -> float:
    return minutes / 60 * ADJUSTER_USD_PER_HOUR


def threshold(error_rate: float = ERROR_RATE, minutes: float = REVIEW_MINUTES) -> float:
    """Pay automatically while error_rate x amount is less than the cost of a review."""
    return review_cost(minutes) / error_rate


def estimate() -> dict:
    model = (TOKENS_IN * USD_IN_PER_M + TOKENS_OUT * USD_OUT_PER_M) / 1e6
    small = [(share, amount) for share, amount in AMOUNTS if amount < threshold()]
    under = sum(share for share, _ in small)
    auto = CLAIMS_PER_DAY * under * PASS_RATE
    average = sum(share * amount for share, amount in small) / under
    return {
        "model_usd_per_claim": round(model, 2),
        "model_usd_per_day": round(model * CLAIMS_PER_DAY),
        "usd_per_adjuster_review": round(review_cost()),
        "threshold_usd": round(threshold()),
        "threshold_if_error_rate_doubles": round(threshold(0.04)),
        "threshold_if_reviews_take_20_min": round(threshold(minutes=20)),
        "auto_paid_claims_per_day": round(auto),
        "expected_wrong_payments_usd_per_day": round(auto * ERROR_RATE * average, -3),
        "review_cost_avoided_usd_per_day": round(auto * review_cost()),
        "audits_to_measure_error_rate": round(1.96 ** 2 * ERROR_RATE * (1 - ERROR_RATE) / 0.005 ** 2, -2),
    }
