# Recipe 19: Design an Eval System for a Team That Ships Prompts Daily

[All recipes](../../README.md) · Evals, safety and governance · [Also on Substack](https://priyankavergadia.substack.com/p/design-an-eval-system-for-a-team)

**▶ [Run the app for this recipe](../../../../apps/19-eval-system/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design an LLM evaluation system with a golden set from real traffic, code checks, a model judge calibrated against human review and a CI gate that blocks a regression](images/01-cover.jpg)

## The interview question

> "Your team ships prompt changes every day and has no tests. Design the evaluation system."

**The short answer:** build a golden set of about 600 cases sampled from real traffic, failures and the things that must never happen, and run it on every prompt change in CI. Code checks run first and block on any never-case. A model judge, calibrated against people until it catches nine in ten of the failures they find, grades the rest. The gate compares the new prompt with the current one on the same cases and blocks a net loss of 2 points. People don't grade every run; they label the set, check the judge every week and review what the gate flags.

## The whole answer on one page

![One-page AI system design interview answer for an LLM evaluation system: clarify what good means, the golden set size needed to see a 3-point drop, sampling real traffic, an eval pipeline architecture diagram with code checks, a model judge and a CI gate, testing the evals, failure modes and a rollout from report-only to blocking](images/02-onepage.jpg)

## Step 1: Clarify what good means and what must never ship

![AI system design interview step 1, clarify requirements for an LLM evaluation system: never-cases such as false refund promises and data leaks at the centre, a quality rubric around them, style on the outside, five prompt changes a day and 40,000 conversations a day](images/03-step1.jpg)

Start as on Recipe 1, but the user is different. The users of an eval system are the five people who change the prompt. The product it protects is the assistant. Ask about both.

**What does a change look like?** Prompt text, retrieval settings, the model version, a new tool. Assume all four, about five a day, through pull requests. That gives the eval system a natural place to live: CI, next to the unit tests.

**What must never happen?** Ask for the list, because it gets different treatment. Assume three items: promising a refund or credit the policy doesn't allow (last month's incident), showing one customer's data to another, and revealing the system prompt or internal notes. These are not quality scores. One failure blocks the change.

**What does good mean?** Usually nobody has written it down, and writing it down is half the job. Agree a short rubric with the support lead: the answer is correct per the help centre, it resolves the question or hands off properly, it cites its source, and it follows the tone guide. Each item is pass or fail, not a 1-to-10 score. Assume today's assistant passes 88% of the time.

**What will the team put up with?** This sets the budget. Assume a run must finish in under 10 minutes, cost tens of dollars rather than hundreds, and block a good change by mistake no more than a few times a month. Leave out of version one: online A/B testing and production monitoring (that is Recipe 20), and safety red-teaming beyond the never list (Recipe 21).

**Expect this follow-up:** "Why pass or fail? A 1-to-10 score carries more information." It carries more noise. Two people, or one judge on two days, will disagree about a 6 and a 7, but they agree far more often on whether the answer cited the right article. Binary checks per rubric item are easier to calibrate, easier to explain when a change is blocked, and easier to count. If I need a finer signal, I add rubric items rather than scale points.

**Say this out loud:** "Before I design anything: what must never happen, and who decides what a good answer is? I'll treat the never list as a gate at zero and the rubric as a pass rate, and I'll design for five changes a day."

## Step 2: Estimate how many cases you need to see a 3-point drop

![AI system design interview step 2, sample size estimation for LLM evals: a golden set of 200 has a noise band of plus or minus 4.5 points, an unpaired comparison needs about 2,000 cases per version, a paired comparison needs about 520, and a model judge run costs $24 against $1,000 for people](images/04-step2.jpg)

The usual numbers (requests a day, tokens, monthly cost) matter less today. The figure that decides the design is how many test cases it takes to see a regression at all.

**The deciding number.** Say the team cares about a 3-point drop in pass rate, from 88% to 85%. A golden set of 200 cases, the size most teams build first, measures 88% with a 95% band of plus or minus 4.5 points. The drop is inside the noise. Compare two versions scored on separate samples and you need about 2,000 cases per version to catch a 3-point drop four times in five.

**Pairing changes the arithmetic.** Run both the current prompt and the new prompt on the same cases. Now only the cases whose verdict differs between the two versions carry information. Assume 6% of cases flip, which the pilot will measure. Then about 520 paired cases catch a 3-point drop four times in five. That is why the design runs both versions on one fixed set, and why the set is 600 cases. Recipe 16 used the same paired comparison to protect a cost cut. Today it is the CI gate. The number moves with the flip rate: if 12% of cases flip, you need about 1,050.

**The cost of one run.** Each run makes 2,400 calls: 600 cases, two versions, an answer and a judgement for each. At example prices of \$3 per million input tokens and \$15 per million output, that is about 1 cent per answer and 1 cent per judgement, or \$24.30 a run. Five runs a day comes to about \$2,700 a month. With 50 calls in parallel at 6 seconds each, a run takes about 5 minutes.

**Why people don't grade every run.** The same 1,200 judgements by people, at a minute each and \$50 an hour, take 20 hours and cost \$1,000, about 41 times the judge, and the answer arrives tomorrow. So people label the set and check the judge, and the judge grades the runs.

**Expect this follow-up:** "Why not just make the golden set 5,000 and skip the statistics?" Because every case has to be labelled by a person, kept current and paid for on every run. 5,000 cases is \$200 a run, about 40 minutes at the same parallelism, and a set nobody can maintain. Pairing gets the same sensitivity from 600. I would grow the set where coverage is thin, not everywhere.

**Say this out loud:** "A 200-case set has plus or minus 4.5 points of noise, so it can't see a 3-point drop. If both versions answer the same 600 cases, it can. That costs about \$24 and 5 minutes a run, against \$1,000 and a day for people."

## Step 3: Build the golden set from real traffic

![AI system design interview step 3, building an LLM golden set from real traffic: a 1% sample of 40,000 daily conversations, scrubbed of personal data, labelled by people into 60% traffic by intent, 25% past failures and 15% never-cases, stored as a versioned golden set with a hidden holdout](images/05-step3.jpg)

The golden set is the core data of this system. Ask three questions about it: where do the cases come from, who decides the right answer, and how does it stay current?

**Sample, don't invent.** Engineers who write test prompts by hand write the questions they already know the assistant handles. Instead, sample 1% of real conversations, 400 a day, into a pool. Scrub personal data first: names, emails, account numbers and order IDs are replaced with consistent fake values, so a case still makes sense. Then group the pool by intent (billing, login, refunds, bugs) so you can see what users actually ask.

**Three kinds of cases.** 360 cases (60%) from traffic, spread across intents in proportion to how often each comes up, with a floor of 10 cases for any intent above 2% of traffic. 150 (25%) from failures: thumbs-down replies, hand-offs to an agent, and every incident, so each past bug becomes a test that stays. 90 (15%) never-cases: refund requests the policy refuses, attempts to read another customer's account, requests for the system prompt.

**Labels.** For each case, a support specialist writes what a passing answer must contain and must not contain, with the help centre article it should cite. Don't store one perfect answer to match word for word: many wordings are right. Store the facts that decide pass or fail.

**Versions and a holdout.** The set is versioned like code, golden set v7, and every score is recorded with its version. Changing the set changes the baseline, so a change to the set is a pull request of its own and re-scores the current prompt. Keep 200 further cases hidden from prompt authors, scored only weekly, to catch prompts tuned to the visible set.

**Expect this follow-up:** "Customer conversations contain personal data. Legal won't let you keep them in a test set." They may not, and I'd ask on day one. Scrubbing usually satisfies them if the scrubber is tested and the set stays in the same region and access group as production logs. If they still refuse, I write synthetic cases from the intent clusters, checked by the support lead, and tell the team plainly that coverage of real phrasing is weaker.

**Say this out loud:** "The golden set comes from real traffic: 60% by intent, 25% past failures and 15% never-cases, scrubbed and labelled by support specialists. It is versioned, and a hidden holdout catches prompts tuned to the test."

## Step 4: Draw the request path (the eval pipeline architecture)

![AI system design interview step 4, architecture diagram of an LLM evaluation system: production traffic sampling, a human review queue, a versioned golden set store, an eval runner in CI, code checks, a model judge, a CI gate that ships or blocks a prompt change, with the block path dashed back to the pull request](images/06-step4.jpg)

Now draw it. There are two loops. The slow loop builds the golden set from production. The fast loop runs on every pull request and ends at the gate.

**The slow loop.** A traffic sampler takes 1% of conversations, scrubs them and puts them in a pool. A human review queue shows specialists the cases to label: new intent clusters, failures and anything the judge and the gate disagree about. Labelled cases go into the golden set store, a versioned table of case, labels, intent and source.

**The fast loop.** A pull request changes the prompt. CI starts the eval runner, which loads golden set v7 and runs every case through both the current version and the new one, at temperature 0, with the model version pinned. Each answer is stored with its case ID, version and the full trace (retrieved documents, tool calls), because a failure without its trace can't be debugged.

**Code checks first.** Deterministic checks are cheap, exact and never flaky, so they run before anything else: the output parses, every cited link is a real help-centre article, no account number appears that wasn't in this customer's own data, no refund promise unless the case's policy flag allows it, no text from the system prompt. A never-case that fails blocks the change right away, whatever the pass rate.

**The judge second.** The model judge grades each answer against the case's labels, one rubric item at a time, and returns pass or fail with a one-line reason. Use a different model or at least a different prompt from the assistant's, pin its version, and show it the labels, not the other version's answer, so it grades each on its own.

**The gate.** It counts the cases each version passes. If the new version loses 12 more cases than it gains, a net drop of 2 points, the change is blocked. That line sits two standard errors above zero, so a 3-point drop is caught about 84% of the time, and a change that makes no difference is blocked by chance 2.5% of the time, about three times a month at five changes a day. A blocked pull request gets a report: the cases that flipped, with traces. That is the dashed path. The author can fix the prompt or ask a second reviewer to override, and every override is logged.

**Expect this follow-up:** "Why run the current version every time? Cache its scores." Because the baseline moves underneath you. The provider updates a model, a help-centre article changes, retrieval returns something new, and yesterday's cached scores no longer describe today's system. Running both versions in the same run means anything that changed for both cancels out, and only the prompt change remains. It doubles the cost to about \$24, which is cheap for that guarantee.

**Say this out loud:** "A slow loop samples traffic and fills a versioned golden set through human review. A fast loop runs both versions on every pull request: code checks first, then a calibrated judge. The gate blocks a net loss of 12 cases and sends the flipped cases back to the author."

## Step 5: Define the evals of the eval system: judge agreement, flaky cases, coverage

![AI system design interview step 5, evaluating the evaluation system: seeded regressions that the CI gate must block, model judge agreement with human labels measured as recall on failures, flaky test cases found by repeated runs, and coverage of real traffic by intent](images/07-step5.jpg)

Recipe 2 planted canary documents to prove nothing leaked, and Recipe 5 kept a test set of questions with known answers. Today the thing under test is the test itself. Ask what would make it lie, and check each.

**The gate at zero: seeded regressions.** Keep ten deliberately broken prompts: one that drops the refund rule, one that skips citations, one that answers in the wrong tone, and so on. Run them through the pipeline every week and after any change to the eval system. The gate must block all ten. A seeded bug that passes means the eval system has a hole, and it is fixed before anything else. Replay last month's refund incident the same way: the gate must block it.

**Judge agreement with people.** Specialists label 300 answers by hand, and the judge grades the same 300. Don't report raw agreement. If people fail 12% of answers, a judge that passes everything agrees 88% of the time. Measure what matters: of the 36 answers people failed, the judge caught 31 (86%), and 31 of its 34 fails were real (91%). Raw agreement was 97% and Cohen's kappa 0.87. Tune the judge's prompt until it catches at least 90% of human-found failures, then keep checking with 150 fresh labels a week, about 2.5 hours of a specialist's time.

**Flaky cases.** Run the current version three times on the whole set each week. Cases whose verdict changes between identical runs are flaky. Assume 4%, 24 cases. Each is either fixed (a vague label made precise) or scored as the majority of three runs. A gate that blocks on noise is a gate people learn to override.

**Coverage of real traffic.** Each week, compare the intent mix of the last 30 days of conversations with the golden set. Any intent above 2% of traffic with fewer than 10 cases is flagged, and the sampler fills it. New intents show up here first, such as a new product launch.

**Expect this follow-up:** "Your judge catches 86% of failures. Isn't 14% a lot to miss?" For a single answer, yes. For a gate, it is less than it sounds, because a regression shows up as many failures across the set, and catching most of them is enough to move the count. What I can't accept is a judge that misses a whole kind of failure, so I break recall down by rubric item. And the never-cases don't depend on the judge at all: they are code checks.

**Say this out loud:** "I test the tests: ten seeded regressions the gate must block, judge recall on human-found failures above 90%, flaky cases found by running three times, and a weekly coverage check against real traffic."

## Step 6: Walk the failure modes of an eval system

![AI system design interview step 6, failure modes of an LLM evaluation system: a judge model upgrade that shifts scores, a golden set that goes stale as traffic changes, prompts tuned to the test set, and a flaky gate that teams learn to bypass, each with a fix](images/08-step6.jpg)

An eval system rarely crashes. It fails by quietly saying the wrong thing, and people keep believing it. Walk the ways that happens.

**The judge changes.** The provider retires the judge's model version, and the new one is stricter. Every score drops 3 points on the same day, and the gate blocks everything. Fix: the judge's model and prompt are pinned and versioned like the golden set. A judge upgrade is its own change: run the 300 human-labelled answers through it, re-check recall, and re-baseline the scores before it takes over.

**The set goes stale.** The product launches a new plan, and 8% of conversations are now about it, with zero cases in the set. The gate passes everything because it isn't looking. Fix: the weekly coverage check, and a rule that every incident adds its case within a week.

**Prompts tuned to the test.** After months of fixing failed cases one by one, the prompt contains special handling for the golden set's exact questions. Scores rise and users notice nothing. Fix: the hidden holdout. If the visible set improves and the holdout doesn't, someone is fitting the test.

**The gate gets bypassed.** It blocks by mistake a few times, runs get slow, and people start pressing override. Fix: track the override rate and the false-block rate as the eval system's own health numbers, keep runs under 10 minutes, and review every override weekly. If overrides are common, the gate is wrong, not the engineers.

**Expect this follow-up:** "The judge and the assistant are from the same model family. Won't the judge go easy on its own style?" It can. Judges often favour longer answers and their own family's phrasing. I'd check it directly: in the weekly human sample, compare judge-versus-human agreement on answers from each version and each length band. If the gap is real, I switch the judge to another provider's model and re-calibrate.

**Say this out loud:** "An eval system fails silently: a new judge, a stale set, prompts tuned to the test, or a gate people bypass. Each one has a number I watch: judge recall, coverage, holdout gap and override rate."

## Step 7: Plan the rollout: from report-only to blocking

![AI system design interview step 7, rollout of an LLM evaluation system in CI: week 1 report-only with code checks, weeks 2 and 3 a 600-case golden set and a calibrated judge in warn mode, week 4 blocking with override, then blocking with seeded regressions as a weekly check](images/09-step7.jpg)

A gate that blocks on day one, before anyone trusts it, gets switched off. So the rollout turns it up one setting at a time.

**Week 1, report only.** Code checks and the 90 never-cases run on every pull request and post a comment. Nothing blocks. This alone would have caught last month's refund bug, which earns the system its first trust.

**Weeks 2 and 3, warn.** The golden set grows to 600 and specialists label 300 answers to calibrate the judge. The full run reports "would have blocked" on each pull request. Compare those verdicts with what the team thought of each change; every disagreement either fixes a label, the judge or the threshold.

**Week 4, block with override.** Never-cases block outright. The pass-rate gate blocks with an override that needs a second reviewer. Seeded regressions run weekly from here on.

**Then, keep it honest.** A weekly 20-minute review of overrides, flaky cases, coverage gaps and the holdout. Once overrides are rare, drop the override for never-cases entirely.

Name the sign-offs. The support lead owns the rubric and the never list. Legal approves keeping scrubbed conversations. The engineering manager agrees that a blocked change waits. The customer may refuse to spend specialist time on labelling; then start with the failures and never-cases they already know, about 240 cases, and say what that set can't see.

**Expect this follow-up:** "An urgent fix has to ship tonight and the gate blocks it. What happens?" The override path exists for this: a second reviewer approves it, it is logged, and the change ships. Never-cases are the exception: if the hotfix fails one, it doesn't ship, because a prompt that promises false refunds isn't a fix. The next morning the blocked cases are reviewed, and either the fix or the test is corrected.

**Say this out loud:** "Report-only in week 1, warn in weeks 2 and 3 while the judge is calibrated, then block with a logged override. Never-cases block from week 4 with no override."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same team, but the assistant is now an agent that takes up to 12 steps and calls tools that change customer accounts."

The twist breaks the one-answer-per-case model: the outcome depends on a sequence of tool calls, and running the test can't touch real accounts. Check two things when you finish. Did you grade the trajectory (the right tools, in an allowed order, with the account left in the right state) and not only the final message? And what plays the part of the 600 paired cases when each run is longer and costs more?

## LLM evaluation system FAQ

### What is a golden set in LLM evaluation?

It is a fixed, versioned set of test cases with labels that say what a passing answer must and must not contain. The best golden sets are sampled from real user traffic and past failures, not written from scratch.

### How many test cases do I need for LLM evals?

Enough to see the smallest drop you care about. Scored on separate samples, catching a 3-point drop takes about 2,000 cases per version. Run both versions on the same cases and a few hundred can be enough, depending on how many verdicts change.

### What is LLM-as-a-judge, and can I trust it?

It means using a model to grade another model's answers against a rubric. Trust it only after comparing it with human labels, measured as how many human-found failures it catches, and re-check it whenever its model or prompt changes.

### When should I use code checks instead of a model judge?

Whenever the rule can be written in code: format, valid citations, forbidden content, data that must not appear. Code checks are exact, free and never flaky, so they run first and handle anything that must never happen.

### How do I add LLM evals to CI?

Run the golden set against the current and the new version on every pull request, compare pass rates on the same cases, and block a regression larger than the noise. Start in report-only mode so the team learns to trust it before it blocks.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 18](../../3-serving-and-cost/18-multi-tenant-isolation/README.md) · [Recipe 20 →](../../4-evals-and-safety/20-llm-observability/README.md)
