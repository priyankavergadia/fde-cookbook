# App 01: Assistant for HVAC field technicians

A technician asks about a fault code and gets numbered steps, each citing the manual page it came from.

[Read the recipe](../../02-engineering/recipes/1-knowledge-systems/01-answer-framework/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Requirements and what is out of scope |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Requests, cost per request, break-even |
| 3. Data | [step3_data.py](step3_data.py) | Access by brand, bulletins that replace pages, removing personal details |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Filtered search, generation, citation and warning check |
| 5. Evals | [step5_evals.py](step5_evals.py) | Golden set with a zero-miss safety gate |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | No match, no signal, model down |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Shadow, pilot, ramp and rollback |

All data is made up. This is a teaching app, not production code.
