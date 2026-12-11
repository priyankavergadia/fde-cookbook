# App 04: Insurance claim documents into structured records

A claim form arrives, code checks what the model read, and anything doubtful goes to a person.

[Read the recipe](../../02-engineering/recipes/1-knowledge-systems/04-document-extraction-review/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Critical fields, reviewer headcount, deadlines |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Cost per lane, reviewer capacity, escaped errors |
| 3. Data | [step3_data.py](step3_data.py) | Typed fields with a source line, validation and grounding |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Extraction, calibrated score, review queue, idempotent write |
| 5. Evals | [step5_evals.py](step5_evals.py) | Random audit of auto-approved records, nothing lost |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Redelivery, dead letters, backlog, surge |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Review rate from 100% to 7%, only on audit evidence |

All data is made up. This is a teaching app, not production code.
