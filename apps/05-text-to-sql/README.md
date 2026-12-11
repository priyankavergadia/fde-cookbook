# App 05: Sales questions in Slack, answered with the right number

A manager asks about sales in plain words. The model picks a defined metric, and code writes the SQL, enforces access and places the digits.

[Read the recipe](../../02-engineering/recipes/1-knowledge-systems/05-text-to-sql/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Who asks, and what is out of scope |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Sixteen possible answers, model cost, scan cost |
| 3. Data | [step3_data.py](step3_data.py) | Semantic layer, row access in the database, retail calendar |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Plan, resolve, compile, validate, run, reply |
| 5. Evals | [step5_evals.py](step5_evals.py) | Known answers, questions to refuse, access tests |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Cache scoped by access, replay log, channel replies |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Gate with finance, a switch per metric |

All data is made up. This is a teaching app, not production code.
