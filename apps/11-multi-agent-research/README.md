# App 11: Multi-agent research assistant with citations

Six readers research a target company under a time budget, and the brief keeps only sentences that check out against an exact quote in a stored source.

[Read the recipe](../../02-engineering/recipes/2-agents/11-multi-agent-research/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To read, write and check with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model).

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | What "cited" means and what happens at the deadline |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Reading time, token bill, when splitting pays |
| 3. Data | [step3_data.py](step3_data.py) | Stored sources and findings with exact quotes, walled by deal |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Readers with budgets, closed-book writer, citation checker |
| 5. Evals | [step5_evals.py](step5_evals.py) | Zero fake citations, planted errors, key facts found |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Rate-limit pile-up, wrong company |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Backtest, public sources, then the data room |

The six readers run one after another with simulated clocks, not as real parallel processes.

All data is made up. This is a teaching app, not production code.
