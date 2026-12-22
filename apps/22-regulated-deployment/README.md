# App 22: Visit-note drafts inside a hospital's rules

A model drafts a visit note from a transcript, code throws out anything nobody said, and the record system refuses the note unless the treating clinician signed that exact text.

[Read the recipe](../../02-engineering/recipes/4-evals-and-safety/22-regulated-deployment/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To answer with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model). Only ever send it the made-up visit.

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | Who signs, what may leave, what version one won't do |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Load, GPU cost, minutes saved and the break-even edit rate |
| 3. Data | [step3_data.py](step3_data.py) | Retention, deletion, a write-once audit log with no text |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Evidence-linked draft, fact check, signed write to the record |
| 5. Evals | [step5_evals.py](step5_evals.py) | Planted traps, unsigned-write, egress and log-leak tests, edit rate |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Model down, upload retry |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Pilot gate with three sign-offs, off switch |

The network boundary, the signing key and the record system are simulated in memory. The fact check is a word-and-number match, far simpler than a clinical one. All data is made up. This is a teaching app, not production code.
