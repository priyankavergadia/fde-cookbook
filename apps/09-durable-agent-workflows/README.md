# App 09: Invoice agent that survives crashes without paying twice

Each supplier invoice runs as its own workflow: every step is saved, and every payment carries a key, so a crash or a lost reply never sends money twice.

[Read the recipe](../../02-engineering/recipes/2-agents/09-durable-agent-workflows/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To let Claude propose the outcome instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model).

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | What a run is and what must never happen |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Failed steps per night, cost of a blind retry |
| 3. Data | [step3_data.py](step3_data.py) | Fake finance systems, the run journal, idempotency keys |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Resumable steps, retries, model proposal checked by code, writes in a fixed order |
| 5. Evals | [step5_evals.py](step5_evals.py) | Crash at every step boundary and count duplicate writes |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Payment platform down, payment rejected for good |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Shadow first, payments last |

All data is made up. This is a teaching app, not production code.
