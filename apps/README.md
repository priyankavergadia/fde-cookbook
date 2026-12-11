# The apps

One for each [recipe](../02-engineering/recipes/README.md). This is a 30-day series, so a new app arrives with each day's recipe through 30 December. Every app has the same layout, so once you've read one you can read them all.

```
step1_clarify.py        requirements as code
step2_numbers.py        load, cost, the deciding number
step3_data.py           the data and who may see it
step4_request_path.py   the core of the design
step5_evals.py          how you know it works
step6_failures.py       what happens when it breaks
step7_rollout.py        gates, stages, rollback
app.py                  runs all seven
test_app.py             proves it
```

## Run one

Python 3.9 or newer. Nothing to install.

```bash
cd apps/01-answer-framework
```

```bash
python3 app.py
```

```bash
python3 -m unittest -v
```

## Using a real model

By default each app uses a small offline stand-in for the model, so results are the same every time and cost nothing. To call Claude (this needs Python 3.10 or newer and is billed to your account):

```bash
pip install anthropic
```

```bash
export ANTHROPIC_API_KEY=your-key
```

```bash
FDE_LIVE=1 python3 app.py
```

Set `FDE_MODEL` to use a different model. The call lives in [common/llm.py](common/llm.py).

These are teaching apps: data is made up and external systems are simulated in memory.
