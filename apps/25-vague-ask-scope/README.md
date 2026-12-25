# App 25: From "we want AI" to a one-page scope

Fill in what you learned in a discovery meeting and get a one-page scope: the problem in the client's numbers, one first use case, a success number and a 90-day plan. If a number, an owner, a cost or a consequence is missing, it refuses and lists the questions to go back with.

[Read the recipe](../../02-engineering/recipes/5-in-the-field/25-vague-ask-scope/README.md)

## Run it

Python 3.9 or newer. Nothing to install, and no API key.

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

To scope your own meeting, copy [answers.example.json](answers.example.json), edit it and run:

```bash
python3 app.py my_answers.json
```

The example is about a fraud team, and the hours arithmetic assumes the same shape: a queue of items, most of which turn out fine.

To answer with Claude instead of the offline stand-in, see [Using a real model](../README.md#using-a-real-model). Only the sample alert summary uses a model; the scope itself is plain arithmetic.

## The seven steps in code

| Step | File | What it does |
|---|---|---|
| 1. Clarify | [step1_clarify.py](step1_clarify.py) | The discovery questions and what is still unanswered |
| 2. Numbers | [step2_numbers.py](step2_numbers.py) | Where the hours go, ranking the use cases |
| 3. Data | [step3_data.py](step3_data.py) | One access request per owner, labels from outcomes |
| 4. Request path | [step4_request_path.py](step4_request_path.py) | Answers in, one-page scope or refusal out |
| 5. Evals | [step5_evals.py](step5_evals.py) | No invented facts or verdicts, comparison group |
| 6. Failure modes | [step6_failures.py](step6_failures.py) | Late access, new asks |
| 7. Rollout | [step7_rollout.py](step7_rollout.py) | 90-day plan, won't-do list, the day-90 decision |

All data is made up. This is a teaching app, not production code.
