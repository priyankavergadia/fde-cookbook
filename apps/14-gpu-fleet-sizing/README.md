# App 14: A GPU fleet for an open-weights model

Size the fleet from tokens, then run a small simulation of it: requests are admitted by the GPU memory they need, and a full fleet says "busy" at once.

[Read the recipe](../../02-engineering/recipes/3-serving-and-cost/14-gpu-fleet-sizing/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Peak load, request size, latency limit, what happens when full |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | GPU count in three passes, sensitivity, cost |
| 3. Data | [step3_data.py](step3_data.py) | KV cache memory per request, compute limit or memory limit |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Token admission, least-loaded routing, busy replies, cold-start buffer |
| 5. Evals | [step5_evals.py](step5_evals.py) | Open-loop load test: zero hung requests, zero crossed responses |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Zone loss, sick GPU, retry budget |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Shadow, 5%, 25%, 100% and rollback |

No GPU is involved: the model servers are simulated. All numbers are made up. This is a teaching app, not production code.
