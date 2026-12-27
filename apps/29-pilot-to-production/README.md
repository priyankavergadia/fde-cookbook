# App 29: From a 20-person pilot to 8,000 employees

An HR policy assistant opens to one wave at a time, answers each employee from their own country's policy in their own region, and pauses the next wave when the service desk is overloaded.

[Read the recipe](../../02-engineering/recipes/5-in-the-field/29-pilot-to-production/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | What the pilot had that the rollout won't, countries and regions |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Model cost, ticket load and the largest wave the desk can take |
| 3. Data | [step3_data.py](step3_data.py) | Policies by country and group, sign-on attributes, counts-only telemetry |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Wave flag, region router, filtered search, kill switch and rollback |
| 5. Evals | [step5_evals.py](step5_evals.py) | Quality per language, wrong-country and personal-data checks |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Missing country, expired policy, model down, one region switched off |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Wave gate, wave resizing, hand-over criteria |

Regions, single sign-on and feature flags are simulated in memory. All data is made up. This is a teaching app, not production code.
