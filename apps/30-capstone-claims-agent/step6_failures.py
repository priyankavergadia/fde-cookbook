"""Step 6, failure modes: when in doubt, an adjuster decides. Never a denial, never a guess."""
from common.llm import ModelDown
from step3_data import Systems, sample_claim
from step4_request_path import ClaimsWorkflow
from step5_evals import THRESHOLDS, double_payments


def down(*_):
    raise ModelDown("provider outage")


def rate_alarm(paid: int, total: int, normal: float = 0.31, tolerance: float = 0.07) -> bool:
    """A sudden jump in the auto-pay share usually means a bad prompt or model change."""
    return abs(paid / total - normal) > tolerance


def scenarios() -> dict:
    systems = Systems()
    results = {}
    systems.cancel_today("POL-1", day=300)
    stale = ClaimsWorkflow(systems, THRESHOLDS).run(sample_claim(systems, "F-1"))
    results["policy cancelled this morning"] = stale.reasons[0]

    systems = Systems()
    results["model provider down"] = ClaimsWorkflow(
        systems, THRESHOLDS, agent=down).run(sample_claim(systems, "F-2")).reasons[0]
    results["payment reply lost"] = f"{double_payments()} extra payments after retry"
    switched_off = ClaimsWorkflow(systems, {}).run(sample_claim(systems, "F-3"))
    results["kill switch (all thresholds $0)"] = f"{switched_off.route}: {switched_off.reasons[0]}"
    results["auto-pay share jumps to 45%"] = f"alarm: {rate_alarm(45, 100)}"
    return results
