# App 24: Moving to a new model before the old one retires

A router pins every prompt to a prompt version and a dated model snapshot. The new model quietly wraps its JSON in a code block; replay catches it, a prompt fix passes, and a canary can be rolled back with one flag.

[Read the recipe](../../02-engineering/recipes/4-evals-and-safety/24-model-migration/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To answer with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model). Both "old" and "new" then call the same real model, so the planted difference only shows offline.

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | The deadline and what done means |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Real cost per call, and which plan fits the date |
| 3. Data | [step3_data.py](step3_data.py) | Prompt registry, output contracts, replay cases |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Pin table, sticky canary, shadow run, rollback |
| 5. Evals | [step5_evals.py](step5_evals.py) | Code checks, a judge with sides swapped, verdict per prompt |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Downstream parser, alias check, late fallback |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Canary steps and automatic rollback triggers |

Four made-up prompts stand in for three hundred. All data is made up. This is a teaching app, not production code.
