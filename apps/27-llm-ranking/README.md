# App 27: Job ranking with an LLM in the ranking path

A job seeker's search goes through filtered retrieval, a small ranker, an LLM reranker and a few marketplace rules, and still returns results when the LLM is late.

[Read the recipe](../../02-engineering/recipes/5-in-the-field/27-llm-ranking/README.md)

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
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | What good means, hard filters, the fields a model may read |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | GPU cost of one big model against the funnel |
| 3. Data | [step3_data.py](step3_data.py) | Personal fields dropped, job cards, teacher grades and training targets |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Filtered retrieval, two rankers, one-pass reranking, rules, fallbacks |
| 5. Evals | [step5_evals.py](step5_evals.py) | Recall, NDCG, a name-swap gate, A/B sample size |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | A listing that injects instructions, a late or dead model |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | Shadow, slices, gate and a switch back |

Retrieval and the small ranker are word-overlap stand-ins, not trained models. All data is made up. This is a teaching app, not production code.
