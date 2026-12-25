# Recipe 24: Migrate 300 Prompts and 2 Million Users to a New Model

[All recipes](../../README.md) · Evals, safety and governance · [Also on Substack](https://priyankavergadia.substack.com/p/migrate-300-prompts-and-2-million)

**▶ [Run the app for this recipe](../../../../apps/24-model-migration/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: plan an LLM model version migration for 300 prompts and 2 million users with version pinning, replay, shadow runs and a canary release with rollback](images/01-cover.jpg)

## The interview question

> "A new model version is out. Your product has 300 prompts and 2 million users. Plan the migration."

**The short answer:** pin every prompt to a dated model snapshot, so nothing moves by accident. Replay a sample of real logged traffic for each of the 300 prompts through the new model, grade it against the old model's answers with code checks where the output has a shape and a calibrated judge where it is free text, and send only the prompts that fail or matter most to people. Then shadow live traffic, canary by prompt family with a one-flag rollback, and switch the old model off before its retirement date.

## The whole answer on one page

![One-page AI system design interview answer for an LLM model migration: clarify what must not change, prompts a machine can grade versus people, a prompt registry with output contracts, architecture with a model router, replay harness, shadow path and canary split, paired evals, quiet dependencies that break, and a canary rollout with rollback](images/02-onepage.jpg)

## Step 1: Clarify what must not change, and the date you can't move

![AI system design interview step 1, clarify requirements for an LLM model migration: a moving box packed with what must not change (output shape, length, language, refusals), a calendar showing the old model retires in 90 days, and the people who sign off: prompt owners, enterprise customers and legal](images/03-step1.jpg)

Start as on Recipe 1: who uses it, what it does, and what a wrong answer costs. Then ask the question that sets the whole plan: is this migration forced, and by when?

**Why migrate, and by when.** If the new model is only better or cheaper, there is no deadline and you can go slowly. Here the old version retires in 90 days, so the date is the hard constraint. Pinning buys time, not forever.

**What "300 prompts" means.** Ask for the list. Usually there isn't one: prompts live in code, config and a prompt tool. Who owns each one? On a team this size, expect some with no owner at all. Which ones feed code (a parser, a database, another service) and which ones only a person reads?

**What must not change.** The output contract of each prompt: its shape (valid JSON, a label from a fixed set), its length (the UI card holds about 80 words), its language, how it refuses, and its latency budget (autocomplete has 1.5 seconds). The requirement is no worse on anything users or code depend on.

**Who signs.** Each prompt's owning team signs its verdict. Some enterprise contracts require notice before the model behind their features changes, and a few customers will want their own tests first. Legal or compliance signs the prompts in regulated flows.

**What done means.** Every one of the 300 prompts has a recorded verdict, all traffic runs on the new snapshot, and the old one is switched off before the retirement date, with a working rollback until then. Version one migrates; it does not rewrite prompts for new features. One change at a time.

**Expect this follow-up:** "Why not use the provider's alias that always points at the latest version, so you never migrate again?" Because then the provider migrates you, on their schedule, with no replay and no rollback. In production every call names a dated snapshot, and moving it is a deploy with an owner, a test and a way back.

**Say this out loud:** "The retirement date is the constraint. For each prompt I want its owner, its output contract and who downstream depends on it. The goal is no worse on anything code or users rely on, by the date, with a way back."

## Step 2: Estimate the load and cost, then the number that sets the timeline

![AI system design interview step 2, the deciding number for an LLM migration: 300 prompts sorted into 132 graded by code, 123 graded by a judge and 45 for people, with 31 flagged by replay; a timeline where the automated plan finishes in 9 weeks and an all-manual plan runs to 16 weeks, past the old model's retirement at week 13](images/04-step2.jpg)

Load and cost first, because finance will ask. Then the number that decides the design: how many prompts need a person.

**Load.** 2 million users, 30% active a day, five model calls each: 3 million calls a day. One bad hour at 100% is 125,000 broken answers, which is the case for a canary.

**Cost, measured, not read off the price sheet.** Today a call averages 1,800 tokens in and 300 out, at an example \$3 and \$15 per million: \$29,700 a day, \$891,000 a month. The new model's prices are 17% and 33% lower. But its tokenizer counts the same text as 10% more tokens and its answers run 25% longer, so a call costs \$0.0087 instead of \$0.0099, and the bill falls 12%, not 30%. Latency moves the same way: 100 tokens a second instead of 80, but 375 tokens instead of 300, so the time to finish an answer is 3.75 seconds either way.

**The deciding number.** Sort the 300 prompts by how their output can be graded. 132 have a shape a program can check: JSON, a label, extracted fields. 123 are free text where a judge model can compare old and new answers. 45 need a person: regulated wording, brand-critical copy, safety behaviour. So a machine can grade 255, 85%. Say the replay flags 12% of those, 31 more. People review 76 prompts.

At 2 hours a prompt (read 50 old and new pairs, record a verdict) and 3 domain reviewers with 4 hours a day, that is 152 hours, about 13 working days. All 300 by hand is 600 hours: 10 weeks. Add a week of inventory, a week of shadow and four weeks of canary, and the plans take 9 weeks and 16 weeks. The old model retires in 12.9. Only the automated plan fits, with 3.9 weeks to spare.

Where it flips: with no buffer, people could review at most about 206 prompts. If a machine can grade fewer than about 31% of them, the deadline can't be met and you need more reviewers or a fallback model. Each 10 prompts moved to people costs about 1.7 days.

**Expect this follow-up:** "Why should anyone trust a judge model to sign off 123 prompts?" They shouldn't, until it has earned it. For each prompt family, people label 100 old and new pairs and the judge must agree with them at least 85% of the time; a family that misses goes to people, and that is where the 1.7 days per 10 prompts comes from. The judge also gives a verdict on a pair, not an absolute score, which is the easier task.

**Say this out loud:** "Cost and latency I'll measure from replay, per prompt. The number that sets the timeline is how many prompts a machine can grade: 255 of 300 leaves 76 for people, 13 working days, a 9-week plan against a 13-week deadline. By hand it's 16 weeks, which doesn't fit."

## Step 3: Map the data: a prompt registry and a replay set from real traffic

![AI system design interview step 3, data for an LLM migration drawn as a card catalogue: one registry card per prompt with owner, pinned model snapshot, output contract, downstream consumer, traffic share and grader type, plus a replay set of 200 redacted real requests per prompt taken from production traces](images/05-step3.jpg)

Two data sets make this migration possible. A registry that says what each prompt is, and a replay set that says what it is actually asked.

**The prompt registry.** One record per prompt: ID and version, owning team, pinned model snapshot, sampling settings, output contract (schema, label set, length limit, language), who consumes the output downstream, traffic share, risk tier and grader type (code, judge or person). Build it by searching the code for every model call, not by asking teams; you will find calls on an alias and prompts nobody claims. Each gets an owner before it gets a new model.

**The replay set.** For each prompt, 200 real requests from the production traces, sampled across its input types, plus its known hard cases. Recipe 20's traces are what make this possible: they hold the exact rendered prompt, the retrieved documents and the tool results, so a replay sends the new model exactly what the old one saw. Each case keeps the old model's answer as the reference.

**Traffic is lopsided.** Say the top 30 prompts carry 80% of calls, about 80,000 a day each. 120 prompts get under 1,000 a day. A tail prompt may need several days of logs to reach 200 cases; 30-day trace retention covers it.

**Privacy, for the second copy.** Replay data is user data used again. It is redacted as the traces were, stays inside the production boundary, and is deleted when the migration closes. Enterprise tenants whose contracts forbid logging get synthetic cases written with their own team.

**Expect this follow-up:** "Replay uses last week's tool results. Isn't that a false test?" For a prompt it is the right test: same input, different model, so any difference is the model's. What replay can't show is what happens after, when the user reacts or a tool returns today's data. That is what the shadow run and the canary are for.

**Say this out loud:** "First a registry: for each of the 300 prompts, its owner, pinned model, output contract, who consumes the output, and how it gets graded. Then 200 real requests per prompt from the traces, with the old model's answer kept as the reference."

## Step 4: Draw the request path (the migration architecture)

![AI system design interview step 4, architecture diagram for an LLM model migration: app, model router with a pin table per prompt, canary split to the pinned old model and the new model, a traffic logger writing to a trace store, a replay harness and graders (code checks, judge, human review), a shadow path whose answers are never shown to users, and a dashed rollback path to the old model](images/06-step4.jpg)

Now draw it. The live path barely changes. What's new sits beside it: parts that show you the new model's answers before users see them, and a way back in one step.

**Model router.** Every model call goes through one service that reads a pin table: for each prompt ID, which prompt version and which dated snapshot. The pin is the pair, not the model alone, because a prompt fixed for the new model may get worse on the old one. Rolling back means flipping a prompt family to its old pair. Recipe 13's gateway is a natural home for this.

**Canary split.** The router hashes the user ID, so a user stays on one side for the whole canary and doesn't see answers change style from one minute to the next. The split is per prompt family: the tagging jobs may be at 50% while the support bot is at 1%.

**Traffic logger.** Recipe 20's tracing, with each call tagged by prompt version, resolved snapshot and canary side. It also feeds the replay set.

**Replay harness.** A batch job that sends each prompt's 200 cases to the new model, plus once more to the old one to measure noise. It reruns on every prompt change, about \$770 a run with the judge, through the same router, so it tests the same path.

**Graders.** Code checks, then the judge, then people; the result is a verdict per prompt in the registry: pass, fix or review.

**Shadow path.** For the high-traffic prompts, the router sends a copy of 1% of live calls to the new model in the background, about \$261 a day. The answer goes to the graders, never to the user. A shadowed call must never run a tool that writes, so for agent prompts the shadow gets read-only tools, or none.

**Rollback.** The dashed path: one flag per prompt family sends traffic back to the old pinned pair. It takes effect on the next call and is tested by drill before the canary starts.

**Expect this follow-up:** "Why not shadow everything and skip replay?" Shadow only sees today's traffic. A tail prompt with 1,000 calls a day gives 10 shadow answers a day at 1%. Replay gives 200 on day one, chosen to cover its input types, plus the old-vs-old noise run. Shadow catches what replay can't: today's tools and data, real latency under load. You want both, for different prompts.

**Say this out loud:** "All calls go through a router with a pin table of prompt version and snapshot pairs. Beside the live path sit a trace logger, a replay harness with graders, a shadow copy that never reaches users, a sticky canary split per prompt family, and a one-flag rollback."

## Step 5: Define the evals: old against new, in pairs, per prompt

![AI system design interview step 5, evals for an LLM migration drawn as a blind taste test: old and new answers served side by side to a judge with sides swapped, code checks on schema, labels and length, an old-versus-old noise floor of 8%, people reviewing 76 prompts, and gates at zero for broken JSON and new safety failures](images/07-step5.jpg)

The question isn't "is the new model good". It's "for this prompt, is it at least as good as the old one, on the things that matter". That makes every eval a comparison.

**Code checks, on every output that has a shape.** Valid against its schema, label in the fixed set, extracted fields equal to the old model's or to the label, length within the contract, same language as the input, no markdown where the parser expects none. For the 132 shaped prompts this is the whole grade. Gate: zero schema failures on prompts that feed code.

**A judge, in pairs.** For the 123 free-text prompts, a judge sees the old and new answers to the same request and says which is better or that they tie, against a rubric for that prompt family. Each pair is shown twice with sides swapped; a win counts only if it survives. The new model never judges itself: models can favour their own answers. The prompt passes if its net loss (losses minus wins) stays under a set threshold, which Recipe 19 covered.

**Measure the noise first.** Replay the old model against itself. Say 8% of free-text pairs differ in a way the judge notices, just from sampling. A difference between old and new means something only above that floor.

**People, for 76 prompts.** The 45 that always need a person and the 31 the replay flagged. A reviewer sees 50 pairs, blind to which is which, and records a verdict and a reason in the registry.

**The never list.** The red-team and safety suite from earlier this week runs on the new model before any canary: zero new safety failures, zero leaks of the system prompt, zero prompts without a recorded verdict.

**Online, during the canary.** Per family and side: parse errors, re-asks, thumbs, escalations, p95 latency and cost per call. At 1%, the new side gets 30,000 calls a day, so a parse-error rise from the usual 0.2% to 1% shows within a day: 60 errors against 300.

**Expect this follow-up:** "The new model is better on 290 prompts and worse on 10. Do you ship?" Not on those 10. Each gets a prompt fix and a new replay, or stays pinned to the old snapshot while its owner decides, or moves to a fallback model before the date. The average is never the verdict, because a user of a broken prompt doesn't care that 290 others improved.

**Say this out loud:** "Every eval compares old and new on the same request. Code checks for anything with a shape, a calibrated judge in swapped pairs for free text, measured against an old-versus-old noise floor, and people for 76 prompts. Zero broken JSON is a gate, and the verdict is per prompt, never an average."

## Step 6: Walk the failure modes: the quiet dependencies

![AI system design interview step 6, failure modes of an LLM migration drawn as falling dominoes: JSON wrapped in a code block breaks a parser, replies switch to the user's language, longer answers overflow the UI, a floating model alias moves silently, and the eval judge is retired at the same time, each with a fix](images/08-step6.jpg)

Migrations rarely fail because the new model is worse. They fail on prompts and services that depended on how the old model happened to behave.

**A shape that changed.** The new model wraps JSON in a markdown code block, or adds a friendly sentence before it, and a parser in another team's service fails. Fix: structured outputs with a schema where the provider supports it, a contract test that runs the real downstream parser on replay and shadow outputs, and the zero-failure gate.

**Instructions followed more literally.** Newer models often follow instructions more exactly. "Always answer in one sentence" was ignored before and is obeyed now; "never mention competitors" now refuses every comparison question. Fix: the pairs show it, and the prompt gets fixed.

**Habits nobody asked for.** The old model always replied in English; the new one answers in the user's language, and an analytics job that expects English breaks. Answers grow 25% and the summary card cuts them off. Fix: language and length are in the output contract and checked in code.

**Settings that no longer apply.** Some newer models reject parameters the old one accepted, such as temperature on some reasoning models, or count tokens differently, so a max-tokens limit or a context-trimming rule set for the old tokenizer cuts answers short. Fix: the replay runs through the real router with the real settings.

**The model moved under you.** A service called the floating alias, and the provider moved it before your plan started. Fix: the registry search in step 3, and a check that fails any deploy whose model ID isn't a dated snapshot.

**The eval moved too.** If the judge runs on the old model, it retires as well. Don't change the judge in the same weeks as the product: pin it, and move it later against its own human labels.

**Expect this follow-up:** "Week 11, three prompts still fail and the old model retires in two weeks. What now?" Move those three to a fallback, such as another model you already run that passes their replay, pinned and tested like any other. Tell their owners and affected customers. The provider's date doesn't move.

**Say this out loud:** "What breaks in a migration is the behaviour nobody wrote down: a code block around JSON, a language switch, longer answers, a parameter that's gone. So every prompt has an output contract checked in code, and the real downstream parsers run on replay outputs."

## Step 7: Plan the rollout: shadow, canary by prompt family, one-flag rollback

![AI system design interview step 7, rollout of an LLM model migration drawn as a railway junction: trains move from the old track to the new one through stations at 1%, 10%, 50% and 100% of users, with a rollback lever that switches a prompt family back to the pinned old model, and a buffer stop where the old model retires at day 90](images/09-step7.jpg)

The rollout is ordered by risk and by what each step can see, and it ends early, before the provider's date.

**Weeks 1 to 4: inventory, replay, fixes.** Build the registry and pin everything to the current snapshot, so nothing moves by accident. Run the first replay of all 300 prompts, then the noise run. Owners fix flagged prompts and rerun replay; reviewers work through the 76.

**Week 5: shadow.** 1% of live traffic on the top 30 prompts goes to the new model in the background for a week, about \$1,800. Real latency at load, real token counts, real downstream parsers.

**Weeks 6 to 9: canary, by prompt family.** Lowest risk first: internal tools and batch tagging, then shaped outputs, then free text users read, then the regulated prompts. Each family goes 1%, 10%, 50%, 100% of users, held two or three days at each step. 1% is 20,000 users, enough to see the head prompts' metrics move in a day. The tail prompts were proven by replay, because a canary barely reaches them.

**Automatic rollback.** Defined before the start, per family: parse errors above twice the old side's rate, re-asks up a point, p95 latency up 20%, cost per call up 15%. Any one flips the family back to its old pair, and a person decides what's next.

**Customers.** Enterprise tenants with a change-notice clause get notice and their shadow results early. One that wants more time stays pinned, with an end date before retirement, in writing.

**Done.** At 100% with two quiet weeks, remove the old pairs from the pin table and switch the old model off, about four weeks before the provider does. Prompt improvements come after, separately.

**Expect this follow-up:** "The canary looks clean at 50%. Can you skip straight to 100% to save a week?" For a low-risk family with clean metrics, yes, and the plan already has 3.9 weeks of buffer. For the support bot or anything regulated, no: 50% to 100% moves a million users at once, and that is when rare inputs show up.

**Say this out loud:** "Pin everything, replay all 300, fix and review the 76, shadow the head prompts for a week, then canary by family with automatic rollback triggers. The old model goes off four weeks before the provider's date, and prompt improvements come after, as a separate change."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same product, same 300 prompts. The provider has a security problem and retires the old model in 21 days."

The twist breaks this answer in one place: the timeline. Three weeks is 15 working days, and today's review queue alone takes 13. Check two things when you finish. Which prompts do you move without a full review, and what evidence makes that acceptable? And what is your rollback when there is no old model to go back to?

## LLM model migration FAQ

### What is model version pinning?

Calling a dated model snapshot instead of an alias that the provider moves to new versions. A pinned model changes only when you change it, with a test and a way back.

### How do you test a new LLM version before switching?

Replay a sample of real logged requests for each prompt through the new model and compare the answers with the old model's, using code checks for structured output, a calibrated judge for free text and people for high-stakes prompts.

### What is a shadow deployment for an LLM?

Sending a copy of live requests to the new model in the background and grading its answers without showing them to users. Tools that write are disabled on the shadow path.

### Why do prompts break when you upgrade the model?

Because they depended on behaviour nobody specified: an output format, a length, a language, how literally instructions were followed. A new model can change any of these.

### Does a cheaper model version always lower the bill?

No. A different tokenizer and longer answers can eat much of a price cut, so measure tokens per call on replayed traffic, per prompt, before telling finance.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 23](../../4-evals-and-safety/23-agent-patch-checks/README.md) · [Recipe 25 →](../../5-in-the-field/25-vague-ask-scope/README.md)
