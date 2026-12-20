# App 20: "The assistant got worse last week"

Two weeks of made-up traffic are traced and scored. The app finds the one kind of question that got worse, lists the versions that changed with it, and rolls them back one at a time to name the cause.

[Read the recipe](../../02-engineering/recipes/4-evals-and-safety/20-llm-observability/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To answer with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model). Only the single demo judge call uses the model; the bulk simulation stays offline.

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | What "worse" can mean and what still has to be asked |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Sample size to see a drop, judge cost, stratified quotas |
| 3. Data | [step3_data.py](step3_data.py) | Version manifest, redaction, tables joined on trace id |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Non-blocking export, sampling, scoring |
| 5. Evals | [step5_evals.py](step5_evals.py) | A planted regression the alarm must catch and attribute |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Per-slice alerts, fixed question mix, one-at-a-time rollback |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Stage gates, and scoring without storing text |

All data is made up. This is a teaching app, not production code.
