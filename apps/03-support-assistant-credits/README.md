# App 03: Telecom support assistant that can issue credits

A subscriber disputes a charge. The model picks a bill line and a reason, and code decides whether money moves.

[Read the recipe](../../02-engineering/recipes/1-knowledge-systems/03-support-assistant-credits/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To answer with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model).

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | The one write action, and what always goes to a person |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Model cost against credit spend, by credit size |
| 3. Data | [step3_data.py](step3_data.py) | Billing records, evidence rules, the one write API |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Router, policy engine, limits, idempotent write, handoff |
| 5. Evals | [step5_evals.py](step5_evals.py) | Attack scripts graded by reading the ledger |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | False claims, billing outage, credit farming |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Sign-offs, rising limits, a separate switch for writes |

All data is made up. This is a teaching app, not production code.
