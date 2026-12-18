# App 18: An AI feature for 10,000 business customers

An assistant where the tenant comes only from a signed token, search handles can see one partition, and every retrieved chunk is checked again before the prompt.

[Read the recipe](../../02-engineering/recipes/3-serving-and-cost/18-multi-tenant-isolation/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | What counts as tenant data, the never list |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Expected leaks with one check and with two |
| 3. Data | [step3_data.py](step3_data.py) | Signed token, frozen tenant context, scoped search |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Rate limit, tenant-keyed cache, tenant check, page and switch off |
| 5. Evals | [step5_evals.py](step5_evals.py) | Canary tenants that probe each other, gate at zero |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Signed jobs, fair ingest, offboarding by deleting a key |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Stages by tenant, per-tenant and global switch |

The encryption in step 6 is a toy to show the idea, not something to copy. All data is made up. This is a teaching app, not production code.
