# Recipe 20: The Assistant Got Worse Last Week: Prove It and Find the Cause

[All recipes](../../README.md) · Evals, safety and governance · [Also on Substack](https://priyankavergadia.substack.com/p/the-assistant-got-worse-last-week)

**▶ [Run the app for this recipe](../../../../apps/20-llm-observability/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design LLM observability for a RAG assistant with tool calls, using request traces, version tags, online scoring of sampled answers, feedback signals and A/B tests to confirm a quality drop and find its cause](images/01-cover.jpg)

## The interview question

> "Users say the assistant 'got worse last week'. Design the system that would let you confirm that and find the cause."

**The short answer:** "worse" is a claim about quality, and status codes and latency can't show quality. So trace every request across retrieval, tool calls and model calls, and stamp each trace with the exact versions that produced it: prompt, resolved model snapshot, index build, tool schemas and experiment arm. Score a random sample of about 10,000 answers a day, stratified by intent, with code checks and a calibrated judge model, and join every feedback signal to its trace. Then the complaint becomes a query: score by intent and by version, week over week. The slice that dropped and the version that changed with it name the suspect, and an A/B test that rolls back that one component proves it.

## The whole answer on one page

![One-page AI system design interview answer for LLM observability: clarify what worse means, sample size and judge cost numbers, a trace with version tags, an architecture diagram with tracing, a sampler, an online scorer, a feedback store, a dashboard and an A/B split, fire-drill evals, a line-up of failure causes and the rollout](images/02-onepage.jpg)

## Step 1: Clarify what "worse" means and who saw it

![AI system design interview step 1, clarify an LLM quality complaint: split got worse into wrong answers, more refusals, slower replies and less helpful answers, then ask which users, which questions and since when](images/03-step1.jpg)

Start as on Recipe 1: who uses this, what is it for, and what does a bad answer cost? Then take the word "worse" apart, because the design depends on which kind of worse it is.

"Worse" has at least four meanings, and each points at a different part of the system. Wrong answers point at retrieval or the model. More refusals ("I can't help with that") point at the prompt or a safety setting. Slower replies point at tools or the provider. Less helpful answers, correct but vague, point at the prompt or the model. Ask the customer for five example conversations.

Then ask who and since when. All users, or one plan, language or region? All questions, or one kind? Since a date, or gradually? A sudden start suggests a release; a slow one suggests drift.

Ask what changed last week, and expect the honest answer "we don't fully know". Here three things did: the prompt went from v41 to v42, the docs index was rebuilt with a new chunker, and the provider moved the model alias to a new snapshot. That list is the first finding: if nobody can say what was running on Tuesday, the system has no memory of its own configuration.

Agree on what the system must do. Confirm or reject the complaint with a number and a confidence interval, within a day of a change. Point to the slice and the version that moved. Keep debugging data within the privacy rules. Never slow down or fail a user's request because of monitoring. Left out of version one: automatic rollback and per-user personalisation.

**Expect this follow-up:** "Users complain about everything. How do you decide whether this one is real?" I treat the complaint as a hypothesis, not as data. Complaints are a biased sample. So I look at the measured quality on a random sample for the same period. If it moved, the complaint is real and the slice tells me where. If it didn't, I check whether the mix of questions changed, and then whether my measure can see this kind of failure at all.

**Say this out loud:** "Before I design anything: which of the four kinds of worse is it, for whom, and since when? And can anyone tell me exactly what was running last Tuesday?"

## Step 2: Estimate how many scored answers it takes to see a drop

![AI system design interview step 2, sample size and cost estimation for online LLM scoring: 500,000 answers a day, 2,400 scored answers per side to detect a drop from 85% to 82%, a stratified sample of 10,000 a day, judge cost of $113 a day against $5,625 to score everything](images/04-step2.jpg)

Today the deciding number isn't load or cost. It is how many answers you have to score before a drop is distinguishable from noise.

**The load.** Assume 500,000 answers a day. Each request makes about eight spans: a retrieval, a rerank, one or two tool calls and two model calls. That is 4 million spans a day. At 6,000 input and 400 output tokens and example prices of \$3 and \$15 per million, serving costs 2.4 cents an answer, \$12,000 a day.

**The deciding number.** Say a calibrated judge rates 85% of answers good. To see a drop to 82% at 95% confidence and 80% power, a two-proportion test needs about 2,400 scored answers on each side. A 5-point drop needs about 900. A 1-point drop needs about 21,000, which is why you don't promise to see one point in every slice. Quality problems usually start in one slice, so the 2,400 is needed per slice. With eight intents and a weekly read, that is 343 scored answers per intent per day.

**Why not thumbs.** About 1.2% of answers get a thumb: 6,000 a day. The smallest intent, 3% of traffic, gets 180 a day, and they come from the people who chose to click, mostly angry ones. Thumbs are a useful alarm and a poor measure.

**Why not score everything.** A judge call with the question, the retrieved chunks and the answer is about 3,000 tokens in and 150 out: 1.1 cents. Scoring all 500,000 costs \$5,625 a day, 47% of the serving bill. Score a sample of 10,000 a day instead: about \$113 a day, 0.9% of the bill.

**Why stratify.** Uniform sampling has to run at 2.3% to give the smallest intent its 343, which is 11,500 a day, while the largest intent needs only 0.23%. So give every intent a floor of 400 a day and spread the remaining 6,800 by traffic. The smallest intent gets 604 a day, 4,228 a week. A 10% intent gets 1,080 a day, enough to see a 5-point drop within a day. The number stops deciding when traffic is small: at 5,000 answers a day no slice reaches 2,400 a week, so score everything and read it monthly.

**Storage is not the constraint.** Span metadata is about 2 GB a day. The full text (prompts, chunks, answers) is about 30 GB a day: 900 GB for 30 days, around \$21 a month in object storage. The text is cheap to keep and expensive to leak, so privacy sets the retention, not cost.

**Expect this follow-up:** "Why not just compare this week's average score with last week's?" Because the mix moves. If a price change sent more billing questions this week, and billing is the hardest intent, the average falls with no change to the system. I compare per intent and reweight to a fixed mix. And I compare by version, not only by calendar week, because three changes landed in the same week.

**Say this out loud:** "Seeing a 3-point drop takes about 2,400 scored answers per side, per slice. Thumbs can't give that, and judging everything costs half the serving bill, so I score a stratified 10,000 a day for under 1%."

## Step 3: Map the trace, the version tags and the stores

![AI system design interview step 3, data design for LLM observability: one trace per answer with spans for retrieval, tool calls and model calls, a version manifest with prompt version, model snapshot, index build and tool schema, and stores for span metadata, redacted payloads, scores and feedback joined by trace ID](images/05-step3.jpg)

Most days this step lists sources and owners. Today the data is about the system itself: what one answer leaves behind, and how it is labelled.

**The trace.** One trace per answer, one span per step, using OpenTelemetry and its generative AI conventions so the spans aren't locked to one vendor. Retrieval spans record the query, the index build ID, the top document IDs and their scores. Tool spans record the tool name, schema version, arguments, status and latency. Model spans record the model ID the provider actually returned (not the alias you asked for), the prompt version, tokens in and out, and the finish reason.

**The version manifest.** Every deploy of anything that shapes an answer produces a manifest: prompt version, model snapshot, index build, tool schema versions, retriever settings and feature flags. Its hash, the config ID, goes on every trace with the experiment arm. Now any score can be grouped by any version. The manifests sit in a small registry, and every change is also an event on a change log.

**Four stores, one key.** Span metadata goes to a trace store, 100% of traffic, kept for 13 months so this year can be compared with last. The text goes to object storage after redaction, under a pointer from the span, kept 30 days. Scores go to a table keyed by trace ID, with the scorer's name and version. Feedback events go to a fourth table keyed by trace ID. The app returns the trace ID with every answer, so the interface can attach it to a thumb, a copy or an escalation.

**Feedback that isn't thumbs.** Implicit signals arrive on every conversation: the user asks the same thing again within two minutes, asks for a person, opens a ticket within 24 hours, abandons mid-answer, or copies the answer. Each is noisy alone. Together, joined by trace, they show where to look, and the sampler always scores a trace with a negative signal.

**Who may read what.** Text is redacted on write (account numbers, emails, card details), readable only by on-call engineers, and every read is logged. A customer's deletion request deletes their text by user ID.

**Expect this follow-up:** "Why record the model ID from the response when you know which model you called?" Because I called an alias. A provider can move an alias such as "latest" to a new snapshot without my deploy, and then my config says nothing changed while the answers did. The response carries the snapshot that served the request, so that is what I store. The real fix is to pin a dated snapshot and move it on purpose, as a versioned change.

**Say this out loud:** "One trace per answer, with spans for retrieval, tools and the model. Every trace carries a config ID that resolves to the exact prompt, model snapshot, index build and tool versions. Scores and feedback join on the trace ID."

## Step 4: Draw the request path (the observability architecture)

![AI system design interview step 4, architecture diagram of LLM observability: an A/B split assigns the arm, the assistant emits traces with version tags for retrieval, tool and model spans, a collector redacts them, a sampler sends a stratified sample to an online scorer with code checks and a judge model, and a warehouse joins scores and feedback for a dashboard and alerts](images/06-step4.jpg)

Now draw it. The assistant's own request path is from earlier days; today's diagram is what runs beside it. The rule the interviewer is listening for: monitoring never sits on the user's path.

**On the request path, almost nothing.** The experiment service puts the user in an arm by a hash of the user ID, so they stay in the same arm across sessions. The assistant runs as usual and the SDK records spans in memory. When the answer is sent, the spans go to a local exporter with a bounded buffer. If the collector is down, the buffer fills and spans are dropped and counted. The user's request never waits for telemetry and never fails because of it.

**The collector.** It receives spans, runs redaction before anything is written, splits metadata from text, and writes both.

**The sampler.** It decides after the trace is complete (tail-based sampling), because the reasons to keep one are only known at the end: a tool error, a negative signal, a new config ID. It sends to scoring the stratified 10,000 a day from step 2, plus every trace with a negative signal, plus a fixed share of every new config ID so a change gets scored from its first hour.

**The online scorer.** It reads a queue, off the request path, with two layers. Code checks run on 100% of traces because they cost almost nothing: every citation points at a chunk that was actually retrieved, tool arguments match the schema, a billing answer had a successful billing-tool call, plus refusal phrases and length. The judge model runs only on the sample and grades groundedness (is every claim supported by the retrieved chunks?), whether the question was answered, and tone. It is pinned and calibrated against people, as in the previous recipe, and its version is stored with each score.

**The warehouse, dashboard and alerts.** A columnar warehouse joins spans, scores, feedback and the manifest registry. The dashboard shows quality per intent with confidence intervals, next to retrieval-empty rate, tool error rate, refusal rate, tokens and latency, with every change-log event drawn as a vertical line. Alerts fire when a slice's interval separates from its 7-day baseline, and each alert links to the config IDs that differ between the two periods.

**The A/B split proves the cause.** The dashboard gives a suspect; an experiment proves it. Roll back one component for half of the suspect slice, say the old index build for billing questions, and compare the arms. Billing is 16% of traffic, so it gets about 1,488 scored answers a day, 744 per arm at 50/50: enough to read a 5-point gap in under two days. A 10% arm would take about six.

**Expect this follow-up:** "Why not replay last week's questions through both configs offline instead of running an A/B test?" I'd do both. Replay is fast and safe, and the traces make it possible because they hold the exact questions and the tool results. But replay can't show what users do next, and tools return different data today than last week. Replay finds the suspect in hours; the A/B test confirms it on live traffic.

**Say this out loud:** "Traces leave the request path asynchronously and are dropped before they slow a user. Redaction runs in the collector. A tail sampler sends a stratified sample to an online scorer, and the dashboard shows quality by intent and version with every change marked. An A/B rollback of one component proves the cause."

## Step 5: Define the evals: test the alarm with planted regressions

![AI system design interview step 5, evaluation of an LLM observability system: fire drills that plant a known regression behind a flag, time to detect under a day, attribution to the right config version, judge agreement with people, and a gate of zero traces without a version manifest](images/07-step5.jpg)

Yesterday's evals test the assistant before a release. Today the thing under test is the alarm: does it go off when quality drops, does it point to the right change, and does it stay quiet otherwise?

**The gate at zero: every answer has a complete manifest.** A deterministic check counts traces whose config ID is missing or doesn't resolve in the registry. The target is zero, checked hourly. One untagged path, such as a fallback model added in a hurry, is exactly where the next regression hides. A second check compares traces with requests, so silent span loss shows up as a number.

**Fire drills.** Once a month, plant a known regression behind a flag for a small internal slice: remove the top retrieved chunk, or switch to a weaker prompt. Measure two things. Time to detect: the target is an alert within a day for a 5-point drop in a slice of 10% or more, which step 2's numbers allow. Attribution: the alert must name the planted config ID as the difference. A drill that isn't caught is a bug in the monitoring.

**The judge is checked against people.** Every week, support specialists label 200 of the judged answers. Agreement between judge and people is tracked; if it falls below 85%, alerts based on the judge are paused until it is recalibrated. A fixed anchor set of 500 answers is re-scored after every judge change, so a new judge can't make every slice look worse at once.

**False alarms are a cost.** More than one a week and on-call stops reading them, so count them and tune.

**Expect this follow-up:** "How do you know the judge sees the failure users complain about?" I check its blind spots on purpose. Every week I take traces with strong negative signals (the user asked for a person right after the answer) where the judge scored the answer good, and a person reads them. If a pattern shows up, such as correct but outdated prices, I add a code check or a judge criterion for it and add those cases to yesterday's golden set.

**Say this out loud:** "I test the alarm, not just the assistant: zero untagged traces as a gate, a monthly planted regression that must be caught within a day and attributed to the right version, and a judge checked against people every week."

## Step 6: Walk the failure modes: the usual suspects

![AI system design interview step 6, failure modes behind an LLM quality drop: a model alias moved to a new snapshot, an index rebuild that broke retrieval, a tool API change, a shift in the question mix and a changed judge, each with the version tag or check that exposes it](images/08-step6.jpg)

Walk the usual suspects. For each, ask: which tag or check would have caught it?

**The model alias moved.** The provider changed the snapshot behind "latest". Answers got shorter and refused more. Caught by the model ID on each span; fixed by pinning snapshots and moving them through an A/B test like any other change.

**The index rebuild broke retrieval.** This is last week's culprit in our example. The new chunker split pricing tables across chunks, so billing answers were built from half a table. Grouped by index build, billing quality fell from 84% to 71% while other intents held. Billing is 16% of traffic, so the overall drop was only about 2 points, 85% to 83%, easy to wave away as noise.

**A tool changed underneath.** The billing API added a field or started timing out. The model, missing the data, guessed. Caught by tool span status and the code check that a billing answer needs a successful billing-tool call.

**Nothing changed but the questions.** A price change brought a wave of hard billing questions. Per-intent scores held while the average fell. Caught by reweighting to a fixed mix. Then the honest answer is that users are asking harder questions.

**The measuring stick changed.** A new judge version or a moved thumbs button looks like a quality change. Caught by storing the scorer version and the interface version on the trace, and by the anchor set.

Two failures of the monitoring itself. Spans dropped under load bias the sample towards fast, healthy requests, so drops are counted and alerted on. And the trace store holds customer text, so it is a privacy risk; redaction is tested with planted fake card numbers that must never reach storage.

**Expect this follow-up:** "Three things changed the same week. How do you separate them?" Their timing and their slices are rarely identical. The index rebuild went live Tuesday for all intents, the prompt went out Thursday, and the model snapshot moved on its own date. Grouping by config ID separates traffic by what actually served it. If two changes landed together, I roll back one at a time in an A/B test until the gap closes.

**Say this out loud:** "The usual suspects are a moved model alias, an index rebuild, a tool change, a new question mix and a new measuring stick. Each has a tag or a check that names it, and an A/B rollback confirms it."

## Step 7: Plan the rollout: tracing first, alerts last

![AI system design interview step 7, rollout plan for LLM observability: tracing and version tags on all traffic, online scoring with a calibrated judge, alerts in shadow mode before paging, and every prompt, model and index change shipped behind an A/B test with a rollback flag](images/09-step7.jpg)

Roll out the monitoring the way you'd roll out a feature: each stage earns the next, and a misbehaving stage can be switched off.

**Week 1: traces and version tags on 100%.** Redaction is tested before the first payload is written.

**Week 2: scoring.** Code checks on everything, the judge on the stratified sample, and 300 answers labelled by people to calibrate it. The judge's scores aren't trusted until agreement passes 85%.

**Weeks 3 and 4: alerts in shadow mode.** Alerts are written to a log and reviewed each morning, but page no one. Tune thresholds until false alarms are under one a week, then turn on paging, and run the first fire drill.

**Then: every change behind an A/B test.** Prompt, model snapshot, index build and tool versions ship behind a flag to a small arm, with the scorer watching, before going to everyone. A rollback is a flag change, not a deploy.

Name the sign-offs. Security and privacy approve what text is stored, for how long and who can read it. Legal approves sending conversation text to a judge model. The customer may refuse to store any conversation text. The fallback is to score in flight: the sampler scores the sample as it arrives, keeps the score, the document IDs and the versions, and discards the text. You lose the ability to reread a bad answer, so say so in writing.

**Expect this follow-up:** "The customer wants an answer about last week now, not in a month." I'd give them what exists today. The model ID and token counts are usually in the provider logs, deploy times are in the deploy history, and support tickets have dates. I'd replay a few hundred of last week's support questions through the old and new index builds with a judge, which can point to a suspect in a day. But I'd say plainly that it is a reconstruction, and that the tracing is what keeps us from being here again.

**Say this out loud:** "Tracing and version tags first, because everything else depends on them. Then scoring with a calibrated judge, then alerts in shadow mode, and from then on every change ships behind an A/B test with a rollback flag."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same assistant, but the contract says no conversation text may be stored, and there is no thumbs button."

The twist removes the payload store and the explicit signal. Check two things when you finish. Did you move scoring to the moment the answer is produced, and say exactly what you keep (scores, document IDs, versions, hashes) and what you can no longer debug? And which implicit signals still reach a 2,400-per-side comparison for the smallest intent, and how long does that take?

## LLM observability FAQ

### What is LLM observability?

It is the ability to see what an LLM feature did on each request and how good the result was: traces across retrieval, tool calls and model calls, the versions behind each answer, and quality scores on live traffic. Standard monitoring covers errors and latency; LLM observability adds quality.

### What is the difference between LLM evals and LLM monitoring?

Evals run before a release, on a fixed test set, and block a bad change. Monitoring runs after release, on real traffic, and catches what the test set didn't cover. They share scorers, and monitoring feeds new cases back into the test set.

### What should an LLM trace contain?

One span per step: the retrieval query, index build and document IDs; each tool call with its schema version and status; and each model call with the resolved model snapshot, prompt version, tokens and finish reason. Add a config ID and the experiment arm so every answer can be grouped by version.

### How do you measure LLM answer quality in production?

Run cheap code checks on every answer, score a random, stratified sample with a judge model that is calibrated against people, and join implicit feedback such as rephrasing, escalation and abandonment. Thumbs alone are too sparse and too biased.

### How many samples do you need to detect a drop in LLM quality?

It depends on the baseline and the size of drop. Going from 85% to 82% good at 95% confidence and 80% power takes about 2,400 scored answers per side, and you need that per slice you want to read.

### How do you A/B test a prompt or model change?

Assign users to arms by a hash of the user ID, tag every trace with the arm, and compare scored samples per arm and per intent. Watch guardrail metrics such as escalations and refusals, and size the arms so the comparison finishes in days.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 19](../../4-evals-and-safety/19-eval-system/README.md) · [Recipe 21 →](../../4-evals-and-safety/21-prompt-injection-email/README.md)
