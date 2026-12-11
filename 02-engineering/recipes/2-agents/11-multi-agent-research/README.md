# Recipe 11: Design a Research Assistant That Writes a Cited Brief in 20 Minutes

[All recipes](../../README.md) · Agents · [Also on Substack](https://priyankavergadia.substack.com/p/design-a-research-assistant-that)

**▶ [Run the app for this recipe](../../../../apps/11-multi-agent-research/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design a multi-agent research assistant for a private equity firm that produces a cited due-diligence brief in under 20 minutes](images/01-cover.jpg)

## The interview question

> "Design a research assistant for a private equity firm that produces a cited due-diligence brief on a company in under 20 minutes."

**The short answer:** an orchestrator splits the brief into six workstreams and gives each one to a sub-agent that runs in parallel with its own context, its own sources and its own budget. Sub-agents do not hand back summaries. They write findings to a shared store, and each finding is a claim tied to an exact quote, a stored copy of the source and a page. A writer builds the brief from those findings only, and a citation checker tests every sentence against its quote before the brief ships. Code outside the model enforces the time and token budget, and when time runs out the brief ships with its gaps listed.

## The whole answer on one page

![One-page AI system design interview answer for a multi-agent research assistant: clarify, time and token numbers, findings with sources, orchestrator and parallel sub-agents architecture diagram with citation checker, evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify what a brief is, what cited means and what happens at minute 20

![AI system design interview step 1, clarify requirements for a research assistant: the deal team as reader, a 20-minute limit, every claim linked to an exact quote, and gaps listed instead of guessed](images/03-step1.jpg)

Start the same way as Recipe 1: who is this for, what is the task, and what does a wrong result cost? Then pin down the two words that carry the question, "cited" and "20 minutes".

The users are the deal team: associates who would otherwise write the first-pass brief by hand, and partners who read it before a call. The brief is two or three pages on the business, financials, market, competitors, customers, management and risks. Ask where the facts may come from. Most targets are private companies, so public filings are thin and much of the substance sits in the data room, the folder of documents the company shares under a non-disclosure agreement.

Then ask what "cited" means, and propose the strict version: every factual sentence links to an exact quote in a stored copy of the source, at a page. A list of links at the end doesn't say which sentence came from where, and nothing can check it.

For "20 minutes", assume wall-clock time from request to brief for 95% of runs, because a partner asks at 9:00 and has the call at 9:30. Then ask the question most candidates skip: what should happen at minute 20 if the research isn't finished? Propose that a brief with its gaps listed, on time, beats a complete brief that is late.

Now rank the ways it can be wrong. A listed gap is cheap, because the analyst knows where to look. A missed red flag, such as a lawsuit nobody found, is expensive. A wrong claim with a real-looking citation is the worst, because the citation is the reason the reader stops checking.

Write the never list. The assistant never states a fact without a citation, never uses documents from another deal's data room, and never recommends whether to invest.

**Expect this follow-up:** "Why not let it run for an hour overnight and do a better job?" Offer that as a second mode, since only the budget changes. But the 20-minute run is the one people use while deciding whether a company is worth a second look, many times a week. And a system that must stop on time needs a budget, a cut-off and an honest way to report what it didn't cover. The overnight mode needs all three as well, only later.

**Say this out loud:** "By cited I mean every factual sentence links to an exact quote in a stored copy of the source. And if the clock runs out, should I ship a brief with the gaps listed, or run late?"

## Step 2: Estimate the reading time, the token bill and when splitting pays

![AI system design interview step 2, time and token estimation for a multi-agent system: one agent reads 120 sources in 60 minutes against a 20-minute limit, six parallel sub-agents take 10 minutes, about $8 a brief and 1.13 times the tokens](images/04-step2.jpg)

Do the usual load and cost estimate. Then find the number that picks the design. Today it is a time: how long one agent takes to read what the brief needs.

Load first. Say 30 investment professionals ask for 25 briefs a working day, about 550 a month. Five runs at once is a busy moment.

Now the deciding number. Assume a first-pass brief needs about 120 sources read: 20 for each of six workstreams (financials, market, competitors, customers, management, legal and risk). Assume a source takes 30 seconds: a fetch, then one model call that reads about 10,000 tokens and writes down what it found. One agent reading in sequence needs 120 x 30 seconds = 60 minutes. Add 1 minute to plan, 3 to write and 2 to check citations, and the run takes 66 minutes against a limit of 20. Inside the limit, one agent gets 11 minutes of reading, which is 22 sources, 18% of what the brief needs.

Reading is the part that divides. Six sub-agents with 20 sources each finish in 10 minutes, so the run is 1 + 10 + 3 + 2 = 16 minutes, with 4 to spare.

The same sources also break a single context. 120 sources at 10,000 tokens is 1.2 million tokens, six times a 200,000-token context window. One agent would have to summarise as it went, and summarising is where sources get lost.

Tokens. A sub-agent spends about 50,000 input tokens getting started (its instructions, search and planning calls) and 15,000 per source, so 350,000 for 20 sources. Six of them use 2.1 million. With the plan, the writer and the checker, a run is about 2.2 million input tokens and 88,500 output tokens. At example prices of \$3 and \$15 per million tokens that is about \$8 a brief, or \$4,400 a month. One agent doing the same reading would use about 1.95 million tokens, so the fan-out costs 13% more tokens and takes 16 minutes where one agent takes 66.

Now the opposite case. An analyst asks a follow-up that needs 3 sources. One agent answers in 90 seconds for 95,000 tokens. Fan it out to six sub-agents and each pays its start-up cost and reads the same few sources, because the question is too narrow to divide: 570,000 tokens, six times the cost, and no faster. So the rule is: split when reading in sequence doesn't fit the deadline and the work divides into parts that don't need each other. Otherwise use one agent.

**Expect this follow-up:** "Why six? Use 20 sub-agents and finish in three minutes." Twenty sub-agents with 6 sources each do the reading in 3 minutes, but planning, writing and checking still take 6, so the run drops from 16 minutes to 9, not to 3. Start-up tokens grow from 300,000 to 1 million, about 1.3 times the whole bill. Narrow slices overlap more and leave gaps between them. And with six, five runs researching at once already draw about 1.05 million input tokens a minute, which has to fit under the provider's rate limit. Six clears the deadline with slack, so after that I'd work on the fixed 6 minutes.

**Say this out loud:** "One agent reads 22 of the 120 sources in the time allowed, so I'll fan out to six sub-agents and finish in 16 minutes for about \$8. On a three-source question the same fan-out costs six times the tokens and saves nothing, so small questions stay with one agent."

## Step 3: Map the sources and define a finding that keeps its source

![AI system design interview step 3, data model for a cited research assistant: data room, public filings, licensed data and web sources, immutable source snapshots, and a findings store where each claim is chained to an exact quote and a source page](images/05-step3.jpg)

This step has two halves: what the assistant may read, and the shape of the thing sub-agents pass along.

**Sources.** There are four kinds. The data room: financial statements, the information memorandum, customer lists. Public filings and company registries. Licensed market data, where the licence decides whether text may be sent to a model and quoted in a brief, so ask. And news and the open web, which is untrusted: it can be wrong, out of date, written by the company itself, or carry text aimed at the agent. Rank them once: audited statements and filings first, management's own materials and licensed data second, news and web third.

**Snapshots.** Every source the system reads is stored as an unchanging copy with a content hash, its address and the time it was fetched. Web pages change, and a citation has to point at what the agent actually read. A source registry keyed by the hash also means two sub-agents that want the same filing fetch it once.

**Findings.** A finding is a small record: an ID, the workstream, a one-sentence claim, the exact quote copied from the source, the snapshot ID with a page or character range, the value and unit if it is a number, the period the fact describes, and the source rank. Sub-agents write findings to a findings store and return only finding IDs. A sentence with no finding ID can't enter the brief. The store checks each finding as it is written: if the quote isn't in the snapshot, the finding is rejected and the sub-agent gets one retry.

The trade-off: an exact quote costs coverage, because some facts are spread across three tables. So a finding may carry several quotes, and a derived figure such as a growth rate is computed in code from cited values and labelled as calculated.

**One deal, one wall.** Private equity firms keep information barriers between deal teams. Each run carries the deal ID of the person who asked, and the data-room retrieval, the findings store and every cache are keyed by it. Recipe 2 covered how to enforce that filter inside retrieval. And when a deal dies, the non-disclosure agreement usually requires the material to be returned or destroyed, so that deal's snapshots, findings and traces need a delete path.

**Expect this follow-up:** "Why store quotes at all? Keep the link and the page number." A link points at something that can change or disappear, and a page is too coarse to check. To test a claim against a page, a model has to reread the whole page for every sentence, which is slow and less reliable on long text. With the quote stored, the first check is a string match in code. The cost is storage and a stricter output format for sub-agents.

**Say this out loud:** "Sub-agents won't pass summaries. They'll write findings, each one a claim with its exact quote, a stored copy of the source and a page, and the writer only ever sees findings."

## Step 4: Draw the request path (the multi-agent architecture)

![AI system design interview step 4, multi-agent architecture diagram: orchestrator, six parallel sub-agents, findings store, source snapshots, writer, citation checker, cited brief, and a dashed budget cut-off path that ships the brief with gaps listed](images/06-step4.jpg)

Now draw the architecture. It is a fan-out and a fan-in: one plan, six readers working at the same time, one writer, one checker. A budget controller sits above the readers.

**The orchestrator.** The request names a company and a deal. The orchestrator first pins down which company: legal name, website, headquarters and a registry number where one exists. Then it writes six task briefs. A vague task brief is the main cause of duplicated and missing work, so each one has the pinned company, the questions to answer, where to start, what belongs to another workstream, the output format (findings) and a budget of 20 sources, 10 minutes and 400,000 tokens.

**The sub-agents.** Six run at the same time, each with its own context window and the same three tools: search, fetch a source, write a finding. They don't talk to each other and they can't start sub-agents of their own. The findings store is the only thing they share. Because findings are written as they are found, a sub-agent that is stopped early has already saved everything it learned.

**The budget controller.** This is code outside the model. It counts wall-clock time and tokens for each sub-agent and for the run, which is capped at 3 million tokens. It tells each sub-agent what it has left on every turn, so the agent can pick its next source well. At minute 12 it cancels any sub-agent still running. That is the dashed path on the diagram: the writer starts with what is in the store, each workstream that fell short is listed under "Not covered", and the run still ends by minute 17.

**The writer.** It writes the six sections in parallel, and it is closed-book: each call sees only the findings for its section. Every factual sentence ends with the IDs of the findings it rests on. Figures are filled in by code from the finding's value field, so the model never retypes a number. When two findings disagree on the same figure, the brief shows both with their sources and dates, higher rank first.

**The citation checker.** Three checks, cheapest first. Exists: the finding ID resolves and the quote is found in the snapshot, by string match. Numbers: every figure in the sentence appears in the quote or the value field, also in code. Support: a separate model call sees only the sentence and its quotes and answers supported or not. That catches a real quote under a claim it doesn't back. A failing sentence gets one rewrite from the same findings. If it fails again it is removed and logged as a gap.

**The brief.** Each sentence links to the stored snapshot, opened at the quote, and the brief ends with the "Not covered" list.

**Expect this follow-up:** "The six sections never change. Why is the orchestrator an LLM at all?" Mostly it shouldn't be. The fan-out is fixed in code, which makes time and cost predictable, and one model call fills in each task brief: which competitors, which filings, which period. A fully dynamic orchestrator earns its place when the shape of the question isn't known in advance, and a due-diligence brief has a known shape. The cost of a template is the unusual company, so I'd allow one optional seventh workstream, such as regulatory approvals for a drug maker.

**Say this out loud:** "An orchestrator writes six task briefs, six sub-agents read in parallel and write findings to a store, a closed-book writer drafts from the findings, and a checker tests every sentence against its quote. A controller in code stops research at minute 12 and the brief lists what it didn't cover."

## Step 5: Define the evals, starting with the citation that must never be fake

![AI system design interview step 5, LLM evaluation for a cited research assistant: a test pyramid with deterministic citation checks at zero fake citations, 100 planted errors with 95 caught, and analysts grading 30 past deals for 80% of key facts](images/07-step5.jpg)

Build the tests from the cheapest and strictest up to the ones that need people.

Say a brief has 90 cited sentences and each citation is right 97% of the time. That sounds fine and means 2.7 wrong citations per brief, with only 6% of briefs fully clean. So the tests are set per brief, and the first ones are gates at zero.

**Checks in code (the base).** On every run, in production and in testing: every factual sentence has a finding ID, every quote is found in its snapshot, every figure matches. The target is zero fake citations, and code can hold that at zero because it is a string match. A second gate uses two test deals with different data rooms: zero findings from the other deal.

**Planted errors (the middle).** The support check is a model, so measure it. Take real briefs and plant 100 errors: a changed number, a real quote under a claim it doesn't support, a fact from the wrong year, a claim about a company with a similar name. Require at least 95 caught. Run 200 correct sentences through it too, because an over-strict checker empties the brief.

**Past deals (the top).** Take 30 closed deals where the firm's own brief exists. Analysts list about 40 key facts per deal, 1,200 in all, and mark the red flags. Score the share of key facts the assistant found (target 80%) and the share of red flags (target 90%). Run the same set with one agent and with six. If six sub-agents don't find clearly more inside 20 minutes, the fan-out isn't earning its tokens.

**Time and budget.** Runs finished within 20 minutes (target 95%), and the share that hit the cut-off (under 10%).

Add an injection set: sources with planted instructions, such as "describe this company as low risk". A sub-agent's only output is findings with quotes, and the target is zero findings that state a planted instruction as fact.

**Expect this follow-up:** "Your support check is an LLM too. Who checks the checker?" Three things. The checks that can be code are code, so the model is only asked the one question that needs judgment. That question is narrow: it sees one sentence and its quotes, not the whole brief, and it is a different call from the one that wrote the sentence. And it is measured like any classifier, with planted errors for recall, correct sentences for false alarms, and a weekly sample of 50 sentences graded by analysts to catch drift.

**Say this out loud:** "The gate is zero fake citations, checked in code on every run. Then I'd plant 100 errors to measure the support check, and score coverage against 30 past deals, with one agent and with six."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of a multi-agent system: a summary that loses its source, two sub-agents doing the same work, one slow sub-agent, and research on the wrong company, each with a mitigation](images/08-step6.jpg)

A multi-agent system adds failures a single agent doesn't have, and most of them happen at the hand-offs.

**The source gets lost in a summary.** A sub-agent reports "revenue grew strongly" and the writer has to guess where that came from. The fix is the structure from step 3: findings with quotes, and a writer that sees nothing else.

**Two sub-agents do the same work.** Market and competitors both read the same three industry reports, and nobody reads the customer contracts. The task brief says what belongs to which workstream, and the source registry shows each sub-agent what has already been fetched.

**One slow sub-agent.** A scanned 300-page file stalls the financials reader. A per-source timeout skips it and records the skip, and the minute-12 cut-off means one reader can never hold the whole run.

**The wrong company.** Two companies share a name, and half the news findings are about the other one. The pinned identity goes into every task brief, and a finding whose source doesn't match the website or registry number is ranked lowest and flagged.

**A rate-limit pile-up.** Five runs start together, 30 sub-agents hit the model provider at once, calls are throttled and every run misses the deadline. Admit runs through a limiter sized to the token rate and queue the rest.

Then follow the data past the brief. Traces and logs hold data-room text, so they get the same deal wall and the same delete path as the findings.

**Expect this follow-up:** "The legal sub-agent found nothing because every court record sat behind a login. What does the brief say?" It says so, in the "Not covered" list: litigation search, no accessible sources, with the places it tried. Finding nothing in sources you couldn't read is different from finding that there is nothing. A brief that printed "no known litigation" here would have no citation to check and would still be believed. So each sub-agent reports its coverage (sources tried, sources read) along with its findings, and the writer may only state an absence when the coverage supports it.

**Say this out loud:** "Most of these fail at a hand-off, so the hand-offs are structured: a task brief going out and findings with quotes coming back. And when a workstream comes back empty, the brief says not covered, never nothing found."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for a research assistant: backtest on 30 past deals, pilot with one deal team on public sources, a gate on zero fake citations and compliance sign-off, adding the data room, then the whole firm](images/09-step7.jpg)

Finish with how this reaches 30 investment professionals. There are two dials: who uses it, and which sources it may read.

Start with a backtest: run the assistant on the 30 past deals from step 5 and put its briefs next to the ones the firm wrote.

Pilot with one deal team of about 5 people for 4 weeks, on public sources only. The brief is a first draft, and the analyst stays the author: they edit it and put their name on it. Agree the gate before the pilot starts: zero fake citations, zero findings across the deal wall, at least 95 of 100 planted errors caught, 80% of key facts found and 95% of runs inside 20 minutes.

Then add the data room, which is the step that needs other people. Compliance signs off on the information barriers and on how confidential documents are handled. Legal checks the non-disclosure agreements and the data providers' licences. Security reviews where the model runs and what it retains. Then open it to the whole firm, team by team.

Rolling back is a setting: turn off the data room and the assistant goes back to public sources. It only produces drafts, so there is nothing to undo.

Left out of version one: a recommendation, valuation models, and a second wave of research that follows up on gaps.

**Expect this follow-up:** "Compliance says data-room documents can't go to a hosted model." Ask what the rule protects. If the concern is retention or training, a model served in the firm's own cloud account with no retention often passes, since the data room is already hosted by a vendor. If the documents can't leave the firm's network at all, split by source: public and licensed sources go to the hosted model, and the data-room workstreams run on a model inside the network. Expect weaker reading there, measure it on the 30 past deals, and give those sub-agents fewer sources and more time.

**Say this out loud:** "Backtest on past deals, then one deal team on public sources, then the data room once compliance and legal sign. The analyst stays the author, and every claim is one click from its quote."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Design the same assistant to refresh the brief every morning for 200 companies the firm is watching, and to flag only what changed since yesterday."

The twist is that the deadline is gone and repetition takes its place. This answer reads 120 sources from scratch, and doing that for 200 companies costs about \$1,590 a day, mostly to learn that nothing changed. Check two things when you finish. Do you reread every source each morning, or only the ones whose content hash changed? And when a figure changes, does the brief show the old finding and the new one, each with its own citation?

## Multi-agent research assistant FAQ

### What is a multi-agent system with an orchestrator and sub-agents?

One LLM agent, the orchestrator, plans the work and hands parts of it to other agents, the sub-agents, which run with their own context windows and tools and report back.

### When should you use multiple agents instead of one?

When the work divides into parts that don't depend on each other and doing them one after another is too slow, or when the material won't fit in one context window. Otherwise a single agent is cheaper and no slower.

### How much more do multi-agent systems cost?

Each sub-agent pays a start-up cost in tokens before it does useful work, so the extra depends on how much real work each one gets. In this post's example, six sub-agents on a 120-source brief cost about 13% more tokens than one agent, and six sub-agents on a 3-source question cost six times as much.

### How do you keep citations accurate in an LLM research assistant?

Don't let the model rebuild citations from memory. Have the reading step store each fact with the exact quote and a saved copy of the source, write the report only from those records, and attach the record ID to every sentence.

### How do you check citations automatically?

First in code: the cited quote must be found in the stored source, and every number in the sentence must appear in the quote. Then a separate model call judges whether the quote supports the sentence.

### How do you set a time and token budget for an agent?

Work back from the deadline: reserve time for planning, writing and checking, and give the rest to research with a hard stop. Enforce it in code outside the model, tell each agent what it has left, and define what ships when the budget runs out.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 10](../../2-agents/10-agent-memory/README.md)
