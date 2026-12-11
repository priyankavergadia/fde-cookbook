# App 10: Memory for a sales copilot

The copilot remembers facts per account and habits per rep, replaces old values with new ones, and never loads one customer's notes into another's email.

[Read the recipe](../../02-engineering/recipes/2-agents/10-agent-memory/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To draft and extract with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model).

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Who owns each memory and what must never cross |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Notes per account, how many stay true, cost |
| 3. Data | [step3_data.py](step3_data.py) | Scoped, keyed records with expiry and deletion |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Account resolved in code, access check, load, write with scope checks |
| 5. Evals | [step5_evals.py](step5_evals.py) | Cross-account canary, delete probe, poisoning |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Store down, contact leaves |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Write in shadow first, then read |

All data is made up. This is a teaching app, not production code.
