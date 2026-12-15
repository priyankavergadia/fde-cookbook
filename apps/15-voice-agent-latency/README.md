# App 15: A clinic phone agent that replies within 800 ms

A turn manager streams the reply clause by clause, stops when the caller cuts in, and books nothing without a spoken yes.

[Read the recipe](../../02-engineering/recipes/3-serving-and-cost/15-voice-agent-latency/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Latency targets, and the emergency rule written as code |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Latency budget sequential vs streamed, load, cost per call |
| 3. Data | [step3_data.py](step3_data.py) | Slot cache for offers, system of record for writes, identity check |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Turn manager: end of turn, clause streaming, barge-in, confirmed booking |
| 5. Evals | [step5_evals.py](step5_evals.py) | Gates at zero: missed emergencies, unconfirmed bookings, early disclosure |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Slow model, slow tool, caller who can't be understood |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | After-hours first, gate, per-clinic switch |

There is no audio: speech is text and timings are the assumed ones. All data is made up. This is a teaching app, not production code.
