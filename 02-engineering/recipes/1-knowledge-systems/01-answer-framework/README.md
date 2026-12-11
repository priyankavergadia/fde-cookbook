# Recipe 01: Design an AI Assistant for 8,000 Field Technicians

[All recipes](../../README.md) · Knowledge systems · [Also on Substack](https://priyankavergadia.substack.com/p/design-an-ai-assistant-for-8000-field)

**▶ [Run the app for this recipe](../../../../apps/01-answer-framework/README.md)** · all seven steps in code

![AI system design interview framework for AI engineer and FDE interviews: seven steps in 45 minutes (clarify, numbers, data, request path, evals, failure modes, rollout)](images/01-cover.jpg)

## The interview question

> "Design an AI assistant for 8,000 field technicians who repair commercial heating and cooling (HVAC) units."

**The short answer:** to answer an AI system design interview question in 45 minutes, work through seven steps in order. Clarify the user and the task (5 minutes). Put numbers on load, tokens, cost and latency (5). Map the data and who may see it (5). Draw the request path (12). Define the evals (7). Walk the failure modes (5). Plan the rollout (4). Keep 2 minutes for questions.

## The whole answer on one page

![One-page AI system design interview answer for an LLM assistant: clarify, numbers, data, request path architecture diagram with retrieval and reranking, evals pipeline, failure modes and rollout roadmap](images/02-onepage.jpg)

## Step 1: Clarify the user, the task and the cost of a wrong answer

![AI system design interview step 1, clarify requirements: users, task and cost of a wrong answer for an LLM assistant](images/03-step1.jpg)

Before you draw anything, find out who is asking, what they're trying to get done, and what a wrong answer costs. Those three answers decide most of the design.

Ask the interviewer instead of assuming. Here the answers come back like this. The users are technicians standing next to a broken unit, usually on a phone, sometimes wearing gloves, often with poor signal. The task is narrow: "this unit shows fault E47, what does it mean and how do I fix it?"

The most useful clarifying question is what a wrong answer costs. A wrong fix means a second truck visit, which we'll price at about \$300. A wrong step on a gas line or a live electrical panel is a safety problem. That gives you two design rules before you've drawn a single box: every answer has to point to the manual page it came from, and the assistant has to be allowed to say "I don't know".

Then say what is out of scope. Ordering parts and booking visits can wait for a second version. Saying so out loud protects your time, because nobody finishes everything in 45 minutes.

**Say this out loud:** "Before I design anything, can I check who uses this and what happens when it gets an answer wrong?"

## Step 2: Estimate load, tokens, cost and latency

![AI system design interview step 2, capacity and cost estimation: requests per day, tokens per request, LLM cost per request and latency target](images/04-step2.jpg)

Put rough numbers on the board. They don't have to be right. They have to be written down, so that later choices have something to be measured against.

8,000 technicians asking about 6 questions a day is 48,000 requests a day. The work bunches up in the morning, so assume a peak of around 3 requests per second. That is small. It tells you this is not a scaling problem, so you shouldn't spend your time on sharding and queues.

Each request carries the question plus about eight manual pages. Call it 6,000 tokens in and 400 out. At example prices of \$3 per million input tokens and \$15 per million output tokens, that comes to about 2.4 cents a request, roughly \$1,150 a day, or about \$25,000 a month over 22 working days.

Now you have something to compare. One avoided repeat visit is worth \$300, so the assistant covers its model bill if it prevents about four repeat visits a day across 8,000 technicians. Saying that sentence shows you connect LLM cost to business value.

For latency, a technician on a roof will wait two seconds and will not wait ten. Aim for the first words on screen in under 2 seconds and stream the rest.

**Say this out loud:** "I'll assume 6,000 tokens in and 400 out per request. Tell me if that's far off for your case."

## Step 3: Map the data, its owners and who may see it

![AI system design interview step 3, data sources for retrieval augmented generation (RAG): documents, owners, access control and freshness](images/05-step3.jpg)

This step is easy to skip, and FDE interviews lean on it, because at a real customer the data is where projects get stuck. List each source, who owns it, who may see it, and how often it changes.

There are three sources here. About 40,000 PDF manuals and service bulletins, owned by engineering. About 2 million past work orders, owned by service operations. They hold notes on what fixed the problem last time, and they also hold customer names and addresses. And the parts catalogue, which lives in the ERP system and changes daily.

Access comes next. Employees can see every manual. Contractors from dealer partners may only see the brands they're certified for. In a retrieval-augmented generation (RAG) system that rule has to be applied when you search. It can't be an instruction in the prompt. Recipe 2 is all about this.

Then freshness. Bulletins arrive weekly, and some of them say "stop doing step 4, it's unsafe". So a new bulletin has to be searchable within 24 hours, and it has to rank above the page it replaces.

For work orders, strip names and addresses before anything is indexed. If you're short on time, say you'd launch on manuals and bulletins alone and add work orders later.

**Say this out loud:** "Who owns each of these sources, and who's allowed to see which parts?"

## Step 4: Draw the request path (the architecture)

![AI system design interview step 4, LLM architecture diagram: query, retrieval with access filter, reranker, model generation, citation check, response](images/06-step4.jpg)

Now draw the architecture. Because of steps 1 to 3, every box on the path has a reason to be there. Give this step the most time, about 12 minutes, and talk while you draw.

The question arrives with the unit's serial number attached, because the technician opened the assistant from a work order. That one detail removes the most likely error, which is answering from the manual for a different model.

Search runs over manuals and bulletins, filtered to this model and to the brands this person may see. A reranker keeps the best eight pages. The LLM writes numbered steps, and each step carries the page it came from.

Before anything reaches the phone, a plain code check runs. Does every step cite a page that was actually retrieved? If the source page has a safety warning, is it still in the answer, word for word? If the check fails, the technician gets the manual pages themselves and no generated answer.

Name the trade-offs as you go. The reranker is there because sending 30 pages to the model costs more and reads worse than sending 8. The answer streams because of the 2-second target from step 2. The check is code and not a second model call because it has to give the same result every time.

**Say this out loud:** "I'm filtering by model at search time, so a page from the wrong manual can't reach the prompt at all."

## Step 5: Define the evals

![AI system design interview step 5, LLM evaluation: golden dataset, retrieval and answer accuracy targets, online feedback and a business metric](images/07-step5.jpg)

If you only have time to do one step well in an AI system design interview, make it this one. Say how you'd know the system is right, before launch and after.

Start with a golden set: 300 real questions taken from past work orders, each with the correct fix and the manual page, written up by senior technicians. It costs a few days of expert time and it's the most valuable thing the project owns.

Run it on every change to the prompt, the index or the model, and report three numbers. The right page is in the top eight at least 90% of the time. The answer matches the expert fix at least 85% of the time. The safety warning is never missing. The first two are targets you tune. The third is a gate, and a single miss blocks the release.

After launch, ask one question when the job closes: did this fix it? Also track thumbs-down and the share of questions that got "I don't know".

Then tie it to a number the customer already reports, which here is first-time fix rate. Say you'd aim to move it from 72% to 80%. Those two figures are invented for the example. The point is to name a business metric and not only model metrics.

**Say this out loud:** "I'd want 300 graded examples before I change a single prompt."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of an LLM application: no retrieval match, wrong document, offline, model outage, unsafe output, bad index](images/08-step6.jpg)

Walk through what breaks, and say what the system does in each case. Five or six is plenty.

**No matching page.** The assistant says it found nothing and offers the senior-technician hotline. It doesn't guess, which is how you keep hallucinations out of a repair answer.

**Wrong model's manual.** Handled in step 4 by filtering on the serial number. Say it again here, because it's the failure the customer fears most.

**No signal.** Rooftops and basements have bad coverage. Download the manuals for today's scheduled jobs to the phone each morning, and queue the question until the signal comes back.

**Model is down or slow.** Plain search over the manuals still works, so the tool gets worse without disappearing.

**Dangerous step.** For gas and live electrical work, show the manual's warning word for word and never a rewritten version.

**A bad bulletin gets indexed.** Keep versions of the index so you can roll back to yesterday's in minutes.

**Say this out loud:** "When the model is unavailable the technician still gets search results, so the tool degrades and doesn't vanish."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for an AI assistant: shadow mode, pilot, release gate, staged ramp and rollback](images/09-step7.jpg)

Finish with how the system reaches real users. For a forward deployed engineer this is a large part of the job, so don't let the clock squeeze it out.

Start in shadow mode for two weeks. The assistant answers real questions, nobody in the field sees the answers, and 20 senior technicians grade them. This grows your golden set at the same time.

Then run a pilot with 200 technicians in one region on one brand for four weeks. Pick the gate before the pilot starts: the golden set passes, and first-time fix rate is no worse than in a similar region without the assistant.

Ramp to 25%, 50% and 100% behind a flag per region. Watch cost per day, latency, thumbs-down, the "I don't know" rate and calls to the hotline. Rolling back means turning the flag off, which leaves technicians with plain manual search.

**Say this out loud:** "I'd agree the pass or fail gate with the customer before the pilot starts, so nobody argues about it afterwards."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Design an AI assistant for the 2,500 store managers of a grocery chain. They ask about pricing rules, staffing policy and supplier recalls."

Keep to the time budget for each step. Then check two things. Did you write a number for cost per request? Did you say what happens when a recall notice is wrong or late?

## AI system design interview FAQ

### What is an AI system design interview?

It's a 45 to 60 minute interview round where you design a system built around a large language model (LLM), such as an assistant, an agent or a retrieval-augmented generation (RAG) pipeline. You're expected to cover the architecture and also evaluation, cost per request, safety and rollout.

### How is it different from a classic system design interview?

A classic system design interview focuses on scale: load balancers, databases, caches and queues. An AI system design interview keeps those and adds questions a classic round doesn't ask. How do you know the answers are right? What does each request cost in tokens? What may the model do without a person approving it?

### What do forward deployed engineer (FDE) interviews ask?

FDE interviews use the same kind of question and put more weight on the customer side: clarifying a vague ask, working with the customer's data and access rules, and getting from a pilot to production. In this framework those are steps 1, 3 and 7.

### What do AI engineer interviews focus on?

AI engineering interviews lean on steps 2, 4 and 5: the numbers, the request path and the evals. You need all seven steps for either role.

### How should I split the 45 minutes?

Clarify 5, numbers 5, data 5, request path 12, evals 7, failure modes 5, rollout 4, and 2 minutes for the interviewer's questions.

### Do I need to know exact token prices?

No. State a round assumption, do the arithmetic out loud, and say you'd check the current price list. The interviewer is looking at the method.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[Recipe 02 →](../../1-knowledge-systems/02-enterprise-search-permissions/README.md)
