# App 30: An AI claims agent that cannot pay by itself

An agent reads an auto claim and proposes, plain code decides whether it is paid, and everything else goes to an adjuster.

[Read the recipe](../../02-engineering/recipes/5-in-the-field/30-capstone-claims-agent/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Claim types in scope, may pay, may never deny |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | The auto-approve threshold from review cost and error rate |
| 3. Data | [step3_data.py](step3_data.py) | Claimed facts apart from verified ones, photo hashes |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Tool gateway, checks in code, one-time payment, append-only audit log |
| 5. Evals | [step5_evals.py](step5_evals.py) | Red-team claims that must not be paid, a lost-reply retry |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Stale policy data, outage, kill switch, payout-rate alarm |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Shadow, a small first slice, thresholds that move only on audits |

The policy, estimating and payment systems are simulated in memory. All data is made up. This is a teaching app, not production code.
