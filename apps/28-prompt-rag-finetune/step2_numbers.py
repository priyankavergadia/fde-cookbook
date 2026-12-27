"""Step 2, numbers: when does a fine-tuned model pay for itself? All inputs are illustrative."""
import math

CONTRACTS_PER_MONTH, CLAUSES_EACH = 2_000, 40
LARGE = {"in": 6_000, "out": 400, "usd_in": 5.00, "usd_out": 25.00}     # per clause, per million
TUNED = {"in": 2_000, "out": 400, "usd_in": 0.20, "usd_out": 0.80}
HOSTING_PER_MONTH = 2.50 * 730                   # one dedicated GPU
RETRAIN_PER_MONTH = (16 * 250 + 40 * 150 + 500) / 3      # quarterly: lawyer, engineer, compute
BUILD_PER_MONTH = 20_000 / 12                    # first build spread over a year
LAWYER_MINUTES, LAWYER_USD_PER_HOUR = 15, 250
REDLINES_PER_CONTRACT, CLEAN_SHARE, CLAUSE_TYPES, EDITS_NEEDED_PER_TYPE = 5, 0.60, 12, 2_000


def usd_per_contract(model: dict) -> float:
    return CLAUSES_EACH * (model["in"] * model["usd_in"] + model["out"] * model["usd_out"]) / 1e6


def monthly(contracts: int, tuned: bool) -> float:
    if not tuned:
        return contracts * usd_per_contract(LARGE)
    fixed = HOSTING_PER_MONTH + RETRAIN_PER_MONTH + BUILD_PER_MONTH
    return contracts * usd_per_contract(TUNED) + fixed


def breakeven_contracts(hosting: float = HOSTING_PER_MONTH) -> float:
    saving = usd_per_contract(LARGE) - usd_per_contract(TUNED)
    return (hosting + RETRAIN_PER_MONTH + BUILD_PER_MONTH) / saving


def seconds_to_pay_off(contracts: int = CONTRACTS_PER_MONTH) -> float:
    """Lawyer time a fine-tune must save per review to cover its extra cost."""
    extra = (monthly(contracts, True) - monthly(contracts, False)) / contracts
    return extra / (LAWYER_USD_PER_HOUR / 3600)


def estimate() -> dict:
    edits_per_type = CONTRACTS_PER_MONTH * REDLINES_PER_CONTRACT * CLEAN_SHARE / CLAUSE_TYPES
    return {
        "clause_reviews_per_month": CONTRACTS_PER_MONTH * CLAUSES_EACH,
        "large_usd_per_contract": round(usd_per_contract(LARGE), 2),
        "tuned_usd_per_contract": round(usd_per_contract(TUNED), 4),
        "large_usd_per_month": round(monthly(CONTRACTS_PER_MONTH, False)),
        "tuned_usd_per_month": round(monthly(CONTRACTS_PER_MONTH, True), -1),
        "breakeven_contracts_per_month": round(breakeven_contracts(), -1),
        "breakeven_without_hosting_fee": round(breakeven_contracts(hosting=0), -2),
        "lawyer_usd_per_month": round(CONTRACTS_PER_MONTH * LAWYER_MINUTES / 60 * LAWYER_USD_PER_HOUR),
        "seconds_saved_per_review_to_pay": round(seconds_to_pay_off()),
        "months_to_enough_edits": math.ceil(EDITS_NEEDED_PER_TYPE / edits_per_type),
    }
