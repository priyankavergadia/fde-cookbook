# App 17: Rewriting 500 million product listings in a week

A restartable batch pipeline: shards tracked in a manifest, every output checked for invented facts, and a budget ceiling that stops the run.

[Read the recipe](../../02-engineering/recipes/3-serving-and-cost/17-batch-pipeline/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Definition of done and the never list |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Rate, why the live API is too slow, the bill |
| 3. Data | [step3_data.py](step3_data.py) | Snapshot, shards, SQLite manifest, keyed staging writes |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Orchestrator, batch API, validators, escalation, budget ceiling |
| 5. Evals | [step5_evals.py](step5_evals.py) | Golden set, zero invented facts, stop rules |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Re-run only what is missing, or only one category |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Canary gate, load beside the old text, skip seller edits |

The batch API is simulated in memory over eight made-up listings. This is a teaching app, not production code.
