"""Step 7, rollout: waves behind a gate, resized from measured tickets, then a hand-over."""
from step2_numbers import (DESK_TICKETS_PER_WEEK, EMPLOYEES, FIRST_WEEK_TICKETS_PER_1000, WAVES,
                           max_wave)

HANDOVER_CRITERIA = ("two weeks of on-call without the engineer", "one release through the eval gate",
                     "one rollback drill", "a named content owner per country")


def gate(evals: dict, tickets_last_week: int, measured_rate: float, week4_return: float) -> bool:
    return (evals["release"]
            and tickets_last_week <= DESK_TICKETS_PER_WEEK
            and measured_rate <= FIRST_WEEK_TICKETS_PER_1000
            and week4_return >= 0.5)           # example floor, agreed with the sponsor


def next_wave_size(wave: int, live: int, measured_rate: float, passed: bool) -> int:
    """A failed gate pauses the next wave. People already live keep the assistant."""
    if not passed or wave >= len(WAVES):
        return 0
    resized = int(WAVES[wave] * FIRST_WEEK_TICKETS_PER_1000 / measured_rate)   # half the tickets, twice the people
    return min(resized, max_wave(live, measured_rate), EMPLOYEES - live)


def open_wave(service, sites: list):
    """A wave is a flag change, so it can be reversed without a deployment."""
    service.live_waves |= set(sites)


def ready_to_hand_over(done: set) -> list:
    """The criteria still missing. Empty means the engineer can leave."""
    return [c for c in HANDOVER_CRITERIA if c not in done]
