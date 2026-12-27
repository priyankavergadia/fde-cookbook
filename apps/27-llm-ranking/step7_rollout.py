"""Step 7, rollout: shadow, then slices that each clear the same gate, with one button back."""
from step4_request_path import rank

STAGES = [("shadow", 0), ("small ranker 1%", 1), ("LLM reranker 5%", 5), ("half", 50),
          ("everyone, 1% held back", 99)]


def gate(evals: dict, apply_lift: float, p99_ms: int, exposure: float, cost_ok: bool) -> bool:
    return (evals["release"] and apply_lift > 0 and p99_ms < 400
            and exposure >= 0.8 and cost_ok)


def next_stage(current: str, passed: bool) -> str:
    names = [name for name, _ in STAGES]
    if not passed:
        return names[max(names.index(current) - 1, 0)]
    return names[min(names.index(current) + 1, len(names) - 1)]


def serve(profile, jobs, llm_enabled: bool = True):
    """The button back: one setting drops the LLM and ships the small ranker's order."""
    if llm_enabled:
        return rank(profile, jobs)
    return rank(profile, jobs, llm_ms=float("inf"))
