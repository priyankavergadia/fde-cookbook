# App 26: An AI order desk on top of an old ERP

A purchase order becomes a draft sales order, a rep approves it, and it is written into an ERP with no API exactly once, even when the reply gets lost.

[Read the recipe](../../02-engineering/recipes/5-in-the-field/26-legacy-erp/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | What is read, what is written, which columns may leave |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Model cost, screen-bot load, the stock staleness budget |
| 3. Data | [step3_data.py](step3_data.py) | A cryptic schema, date decoding, a nightly file checked against a manifest |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Read-only replica, connector agent, approved writes with an idempotency key |
| 5. Evals | [step5_evals.py](step5_evals.py) | Replay of past orders, four counts that must be zero |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Lagging replica, month-end, lost reply, moved field |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Approvals, shadow mode, one desk, all desks |

The ERP, the replica and the network boundary are simulated in memory. All data is made up. This is a teaching app, not production code.
