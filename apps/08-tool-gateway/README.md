# App 08: Tool gateway between AI agents and internal services

An agent searches for a tool, and the gateway calls it as the user: checked, confirmed if it writes, trimmed and logged.

[Read the recipe](../../02-engineering/recipes/2-agents/08-tool-gateway/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To let Claude pick the tool instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model).

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | When a call is allowed, and what never happens |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Catalogue size in tokens, call load, savings from trimming |
| 3. Data | [step3_data.py](step3_data.py) | Tool registry, field tags, users and agents |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Filtered search, policy check, confirmation, short-lived token, trimmed reply, audit |
| 5. Evals | [step5_evals.py](step5_evals.py) | Zero unauthorized calls, zero leaked canaries, search hit rate |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Identity provider down, runaway loop, broken tool |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Rings, release gate, off switches |

All data is made up. This is a teaching app, not production code.
