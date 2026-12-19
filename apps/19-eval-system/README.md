# App 19: Tests for a team that changes its prompt every day

A gate that runs the current and the new prompt on the same 600 cases, blocks on any broken never-rule or a net loss of 12 cases, and is itself tested with ten broken prompts.

[Read the recipe](../../02-engineering/recipes/4-evals-and-safety/19-eval-system/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To answer with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model). Live runs use only 20 cases.

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Never list, rubric, the prompt under test |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Why 200 cases aren't enough, paired sample size, cost per run |
| 3. Data | [step3_data.py](step3_data.py) | Golden set mix, scrubbing personal details |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Paired run, code checks, judge, gate |
| 5. Evals | [step5_evals.py](step5_evals.py) | Seeded regressions, judge calibration, flaky cases |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Coverage gaps, tuning to the test, judge swaps, overrides |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Report, warn, block, and who may override |

All cases are synthetic. This is a teaching app, not production code.
