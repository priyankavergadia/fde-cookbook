"""Step 2, numbers: why a large model cannot score every candidate. All inputs are illustrative."""
SEEKERS_PER_DAY, SEARCHES_EACH, PEAK_FACTOR = 20_000_000, 2.5, 3
RETRIEVED, TO_LLM = 1_000, 40
SEEKER_TOKENS, CARD_TOKENS, FULL_JOB_TOKENS = 500, 64, 200
GPU_FLOPS, UTILISATION, GPU_USD_PER_HOUR = 1e15, 0.40, 2.50
TEACHER, SMALL, RERANKER = 70e9, 150e6, 3e9           # parameters
LATENCY_MS = {"retrieve": 40, "features": 30, "small ranker": 50, "LLM reranker": 130,
              "re-order": 10, "network": 40}


def gpu_seconds(params: float, tokens: float) -> float:
    """Scoring only reads the prompt: about 2 x parameters x tokens operations."""
    return 2 * params * tokens / (GPU_FLOPS * UTILISATION)


def estimate() -> dict:
    per_day = SEEKERS_PER_DAY * SEARCHES_EACH
    peak = PEAK_FACTOR * per_day / 86_400
    naive = gpu_seconds(TEACHER, SEEKER_TOKENS + RETRIEVED * FULL_JOB_TOKENS)
    one_pass = SEEKER_TOKENS + TO_LLM * FULL_JOB_TOKENS
    funnel = (gpu_seconds(SMALL, SEEKER_TOKENS + RETRIEVED * CARD_TOKENS)
              + gpu_seconds(RERANKER, one_pass))
    teacher_hours = gpu_seconds(TEACHER, 100_000_000 * (SEEKER_TOKENS + FULL_JOB_TOKENS)) / 3600
    return {
        "requests_per_day": int(per_day),
        "peak_requests_per_second": round(peak),
        "gpu_seconds_70b_on_everything": round(naive),
        "gpu_seconds_funnel": round(funnel, 2),
        "times_cheaper": round(naive / funnel),
        "peak_gpus_naive": round(naive * peak, -3),
        "peak_gpus_funnel": round(funnel * peak, -1),
        "monthly_usd_naive_millions": round(naive * peak * GPU_USD_PER_HOUR * 720 / 1e6),
        "monthly_usd_funnel_thousands": round(funnel * peak * GPU_USD_PER_HOUR * 720 / 1e3),
        "tokens_one_pass": one_pass,
        "tokens_40_separate_prompts": TO_LLM * (SEEKER_TOKENS + FULL_JOB_TOKENS),
        "teacher_labels_usd_per_month": round(teacher_hours * GPU_USD_PER_HOUR, -3),
        "latency_budget_ms": sum(LATENCY_MS.values()),
    }
