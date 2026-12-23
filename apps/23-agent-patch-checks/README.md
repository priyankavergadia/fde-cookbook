# App 23: Checking an agent's security patches

Each patch has to prove itself: stay inside the flagged function, fail a test before the fix, pass it after, and scan clean. Rules written in code then send it to auto-merge or to a person.

[Read the recipe](../../02-engineering/recipes/4-evals-and-safety/23-agent-patch-checks/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To answer with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model). The model only writes the reviewer's summary.

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | The three claims and what never merges alone |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Review hours needed against hours available |
| 3. Data | [step3_data.py](step3_data.py) | Finding, patch and the evidence record |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Diff scope, reproduce, verify, risk rules, merge service |
| 5. Evals | [step5_evals.py](step5_evals.py) | Eight planted bad patches, none may auto-merge |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Stale base, sandbox down, revert |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Shadow, dependency bumps, one-function fixes |

[sandbox.py](sandbox.py) is a pretend sandbox. No patch code is ever executed: each patch picks one of a few code versions written into the app, and the checks run against that. A real system needs an isolated container. All data is made up. This is a teaching app, not production code.
