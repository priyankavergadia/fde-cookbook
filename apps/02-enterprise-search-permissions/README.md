# App 02: Search over bank documents that respects permissions

An employee asks a question and gets a cited answer built only from documents they can open.

[Read the recipe](../../02-engineering/recipes/1-knowledge-systems/02-enterprise-search-permissions/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Fail closed, and one reply for missing and locked |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Load, cost, index size, how much one person can see |
| 3. Data | [step3_data.py](step3_data.py) | Nested groups, inherited and denied access, syncing the copy |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Permission filter inside the search, recheck, citation check |
| 5. Evals | [step5_evals.py](step5_evals.py) | Leak test, golden set, index compared with source |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Identity outage, shared cache, over-shared documents |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Zero-leak gate, staged ramp, a switch per source |

All data is made up. This is a teaching app, not production code.
