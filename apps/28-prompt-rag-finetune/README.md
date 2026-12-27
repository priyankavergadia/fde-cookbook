# App 28: Contract review in house style

Each clause of a contract gets a redline from the current playbook, checked in code before a lawyer sees it, and a fine-tuned model has to earn its place.

[Read the recipe](../../02-engineering/recipes/5-in-the-field/28-prompt-rag-finetune/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Positions and voice, and what is out of scope |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Cost of each option and the fine-tuning break-even |
| 3. Data | [step3_data.py](step3_data.py) | Versioned playbook, precedents, which logged edits may train a model |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Clause typing, filtered precedent search, draft, checks in code, fallback |
| 5. Evals | [step5_evals.py](step5_evals.py) | Golden set with a zero-miss gate and a playbook-change test |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | A stale model, walled precedents, hidden clauses, unread approvals |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | When to test a fine-tune, when to ship it, how to switch back |

No model is actually fine-tuned here; a stand-in plays the stale one. The playbook has two clause types. All data is made up. This is a teaching app, not production code.
