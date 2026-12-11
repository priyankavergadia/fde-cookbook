# App 07: Agent that fixes failing CI runs

A test goes red, the agent works in a sandbox with no secrets, and only a patch that survives a separate verifier becomes a pull request.

[Read the recipe](../../02-engineering/recipes/2-agents/07-coding-agent-ci/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | What "fixed" means, and what the agent never does |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | CI runs to merged fixes, compute against review time |
| 3. Data | [step3_data.py](step3_data.py) | Sandbox boundary, patch policy, push broker |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Triage, agent loop with budgets, clean-checkout verifier |
| 5. Evals | [step5_evals.py](step5_evals.py) | Prompt injection suite and cheat suite, both must score zero |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Already fixed, review caps, secret scrubbing, code owners |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Shadow mode, gate, switches |

The sandbox is simulated in memory: nothing the model writes is ever executed. A real one needs a microVM per attempt.

All data is made up. This is a teaching app, not production code.
