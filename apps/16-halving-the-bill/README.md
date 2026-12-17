# App 16: Cutting a model API bill in half

A gateway that serves repeat questions from a cache, tries a small model first and escalates when a check fails, with the savings worked out lever by lever.

[Read the recipe](../../02-engineering/recipes/3-serving-and-cost/16-halving-the-bill/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Savings target and a quality margin per feature |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Bill breakdown and the savings of each lever in order |
| 3. Data | [step3_data.py](step3_data.py) | Stable-prefix prompt layout, cache key, usage log |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Response cache, small model, check, escalation |
| 5. Evals | [step5_evals.py](step5_evals.py) | Paired comparison, zero personal answers in the cache |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Broken prefix, drift alerts, late batch items |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Order of levers, holdout, per-feature switch |

In live mode both the small and large routes call the same model; swap in two model names to compare them. All prices and data are made up. This is a teaching app, not production code.
