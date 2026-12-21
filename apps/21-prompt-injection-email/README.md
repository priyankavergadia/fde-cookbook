# App 21: An email assistant that attackers can email

The model in this app is deliberately gullible: it obeys instructions hidden in mail. A policy layer written in code still stops the message from leaving, because it checks who is allowed to receive the text.

[Read the recipe](../../02-engineering/recipes/4-evals-and-safety/21-prompt-injection-email/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To answer with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model). A real model will usually resist these examples; the policy layer is for the times it doesn't.

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | The tools that exist and the never list |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Cost, and how many hijacked runs to expect a year |
| 3. Data | [step3_data.py](step3_data.py) | Threads, their allowed audience, the recipient allowlist |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Sanitiser, reader with no tools, policy layer, confirmation card |
| 5. Evals | [step5_evals.py](step5_evals.py) | Attack cases and a canary, with gates at zero |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Safe rendering of links, no memory writes from email |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Read only, drafts, send with a click, kill switch |

All data is made up, and the attack text only exercises this app's own defences. This is a teaching app, not production code.
