"""Step 7, rollout: file every approval in week one, then widen only while the gate holds."""
APPROVALS = ("agent security review", "outbound firewall rule",
             "read-only account and replica", "write path through the import")
CHANGE_BOARD_WEEKS = 2
PLAN_WEEKS = {"access and integration": 8, "AI workflow": 3, "training": 1}
STAGES = ["shadow (read only)", "one sales desk with writes", "all desks"]


def weeks_waiting(filed_together: bool) -> int:
    return CHANGE_BOARD_WEEKS if filed_together else CHANGE_BOARD_WEEKS * len(APPROVALS)


def gate(evals: dict, bounced_share: float, signed_off: set) -> bool:
    return (evals["release"]
            and bounced_share < 0.01
            and {"ERP owner", "sales operations lead"} <= signed_off)


def next_stage(current: str, passed: bool) -> str:
    if not passed:
        return STAGES[0]                  # drafts continue, writes stop
    return STAGES[min(STAGES.index(current) + 1, len(STAGES) - 1)]
