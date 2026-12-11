# App 06: Stop quoting deleted documents

A policy is deleted at the source, and the assistant stops quoting it even while its chunks are still in the index.

[Read the recipe](../../02-engineering/recipes/1-knowledge-systems/06-index-freshness/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | What counts as deleted, and the time budget |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Crawl time, rebuild staleness, embedding cost |
| 3. Data | [step3_data.py](step3_data.py) | Sources, stable ids, the document registry |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Change capture, two-lane queue, tombstones, registry check at search |
| 5. Evals | [step5_evals.py](step5_evals.py) | Plant a fact, change the document, ask again |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Reconcile with a breaker, answer cache, restored backups |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Gate, one source at a time, rollback |

All data is made up. This is a teaching app, not production code.
