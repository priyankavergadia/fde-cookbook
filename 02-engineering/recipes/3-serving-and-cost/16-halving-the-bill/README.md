# Recipe 16: Cut a $400,000-a-Month Model API Bill in Half Without a Quality Drop

[All recipes](../../README.md) · Serving, latency and cost · [Also on Substack](https://priyankavergadia.substack.com/p/cut-a-400000-a-month-model-api-bill)

**▶ [Run the app for this recipe](../../../../apps/16-halving-the-bill/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: the company spends $400,000 a month on LLM model APIs, cut the cost in half without a visible quality drop](images/01-cover.jpg)

## The interview question

> "The company spends \$400,000 a month on model APIs. Cut it in half without a visible quality drop."

**The short answer:** find where the tokens go before you change anything. Tag every call with its feature and split the bill into input and output tokens. In the example below, 78% of the bill is input tokens, and 37% of the bill is the same instructions sent again on every call. So start with the two changes that leave the model and the content of the prompt alone: cache the stable prompt prefix, and move overnight work to a batch lane. Then trim context, cache repeated answers, and send easy requests to a small model first. Each of those three goes behind an eval that is precise enough to see the drop you promised not to cause.

## The whole answer on one page

![One-page AI system design interview answer for cutting LLM API cost in half: the bill by feature and by input and output tokens, prompt caching, batch, context trimming, response caching, a small-model-first cascade, the request path architecture diagram, paired evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify what is in the bill and what "visible" means

![AI system design interview step 1, clarify requirements for LLM cost optimization: a tug of war between the finance team asking for half the bill and the product owner protecting quality, with the agreed margin of one point in the middle](images/03-step1.jpg)

Start as on Recipe 1: who is this for, and what does a wrong result cost? Here two groups pull in opposite directions. Finance wants \$200,000 back. Each feature has an owner who answers for its quality. Your first job is to write down what both will accept.

**What is in the \$400,000.** Ask to see the contract. If the company has committed to a yearly spend or bought reserved capacity, using fewer tokens may not lower the invoice until renewal. Then agree the baseline with finance: cost per request for each feature, at this month's traffic. If traffic grows 30% during the project, a raw invoice will hide the saving.

**What "visible" means.** Visible to whom, and on which measure? Each feature gets one named metric and one margin. For the support assistant, the share of conversations resolved without a person. For reply drafts, how much the human agent edits the draft before sending. For ticket tagging, agreement with human labels. A workable margin: no more than 1 point worse, at 95% confidence. The owner signs it before any change ships.

**What can wait.** Ask for the latency need of each feature. Chat needs an answer in seconds. A summary of last night's calls needs to be there by morning. Anything that can wait hours can use cheaper capacity.

**Scope.** Version one keeps the same provider and the same large model. Changing providers changes how every prompt behaves, which means a full re-test of every feature. Renegotiating the price is finance's lever and runs in parallel. Fine-tuning a small model and self-hosting (Recipe 14) are left for later.

**Expect this follow-up:** "The CFO wants half by the end of the quarter. The support product owner refuses any change to the assistant. What do you do?" Split the levers by what they can change. Prompt caching and batch leave the model and the content of the prompt alone, and in this example they deliver \$140,900 of the \$200,000. I would ship those first. For the rest, the owner gets two things: the margin they signed, tested before launch, and a switch that puts their feature back on the old path. If they still refuse, the arithmetic says how far the other features can go without them, and the CFO decides with that number in hand.

**Say this out loud:** "Before I touch anything I need three agreements: the baseline as cost per request by feature, one quality metric and margin per feature signed by its owner, and which work can wait until morning."

## Step 2: Do the numbers: where the $400,000 goes

![AI system design interview step 2, back-of-envelope numbers for LLM cost: a donut chart of a $400,000 monthly model API bill by feature, and a bar showing 78% input tokens against 22% output tokens, with 37% of the bill being a repeated prompt prefix](images/04-step2.jpg)

You cannot cut a bill you have only seen as one line. Break it down twice: by feature, then by input and output tokens. The prices here are illustrative: the large model costs \$3 per million input tokens and \$15 per million output tokens.

**By feature.** Support assistant: 6 million requests a month (200,000 a day), 8,000 input and 400 output tokens each, 3 cents a request, \$180,000. Reply drafts for human agents: 2 million requests, 10,000 in and 600 out, \$78,000. Nightly summaries of tickets and calls: 1.25 million, 12,000 in and 800 out, \$60,000. Ticket tagging: 7 million, 1,500 in and 100 out, \$42,000. Then 23 small features, \$40,000 together. The top two are 64.5% of the bill and the top four are 90%, so I leave the tail alone.

**By token type.** Input tokens are \$312,500, which is 78% of the bill. Output tokens are \$87,500, or 22%. That rules out "write shorter answers" as the plan.

**The deciding number.** Look inside the input. Every support request starts with the same 5,000 tokens: system prompt, policies, tool definitions and examples. Reply drafts repeat 4,000, tagging 1,300 of its 1,500, summaries 2,000. Priced out, those repeated prefixes are \$148,800 a month. So 37% of the whole bill pays for the model to read text it has already read. That sets the order of work: the first lever is to stop paying full price for the repeated prefix. A cheaper model comes last.

**The assumption behind it.** The prefix has to be truly identical from call to call, and the feature needs steady traffic. A feature called twice an hour gets nothing from a cache that expires in minutes, which is one more reason to leave the tail alone.

The other illustrative rates used below: cached input is billed at 10% of the normal input price, writing to the cache costs 25% extra, batch is half price, and the small model costs one sixth of the large one.

**Expect this follow-up:** "The small model is six times cheaper. Why is it your last lever and not your first?" Because it is the only lever that swaps the thing producing the answer, so it carries the most quality risk and needs the most proof. Caching the prefix saves more in this example, \$110,900 against \$48,900 for the cascade, and the model's answers do not change. I also want the eval sets built and trusted on the low-risk changes before I use them to approve a model swap. If the bill were mostly output tokens, the order would flip.

**Say this out loud:** "78% of this bill is input and 37% of it is the same prefix sent again, so I start with caching. Output is 22%, so shorter answers will not get us to half."

## Step 3: Map the data: the usage log and the shape of one prompt

![AI system design interview step 3, data model for LLM cost attribution: one support prompt drawn as a freight train with a 5,000 token stable prefix, 2,400 tokens of retrieved context, 600 tokens of history and question, and 400 output tokens, plus the usage log fields feature tag and cached tokens](images/05-step3.jpg)

Two pieces of data carry this design: a usage log that says which feature spent what, and the layout of each prompt.

**The usage log.** One row per model call: feature tag, prompt template version, model, input tokens, cached input tokens, output tokens, latency, and whether the call was served by the response cache, the small model, an escalation or batch. The token counts come from the usage block the provider returns with each response, so nobody has to estimate them. The gateway from Recipe 13 is the natural place to write this row.

**The shape of a prompt.** A support request has three parts: a 5,000-token prefix that is the same for everyone, 2,400 tokens of retrieved context (8 chunks of 300), and 600 tokens of history and question. Prompt caching matches from the first token forward and stops at the first difference. So the stable part goes first and the changing part goes last. Today the support prompt opens with the date and the customer's name, so the cached share is close to zero. Other things that break a prefix without anyone noticing: a request ID, tool definitions listed in a different order, or two prompt variants in an A/B test.

**Response cache entries.** The key is tenant, language, knowledge base version and the normalised question. The value is the answer, the source document IDs and a timestamp. An entry is only written when the answer used no account data.

**Eval sets.** For each feature, sample 2,000 real requests, spread across intents, with the outcome the owner cares about. Refresh them monthly. These logs contain customer text, so they follow the retention and redaction rules the product already has.

**Expect this follow-up:** "The invoice is one line and nobody tagged anything. How do you get this breakdown in a week?" API keys per team give a rough first cut on day one. Then add a required feature tag at the gateway and log the usage block of every response. Seven days is enough to cover the weekly cycle. For calls that bypass the gateway, match on prompt template text. I would rather present a breakdown with 5% unattributed than wait for a perfect one.

**Say this out loud:** "Every call gets a feature tag and logs its input, cached and output tokens. In every prompt the stable part goes first, because the cache matches from the first token."

## Step 4: Draw the request path (the architecture) and price each lever

![AI system design interview step 4, LLM cost optimization architecture diagram: app, LLM gateway, response cache, router, small model and large model in a row with an escalation arrow, a cache store and usage log below, prompt prefix caching, and a dashed batch lane from nightly jobs through a batch queue to the large model](images/06-step4.jpg)

Draw the path a request takes after the changes, then price each lever. The savings are computed in order, each on the bill the previous one left, and rounded to the nearest \$100.

**The path.** The app calls the gateway, which tags the call. Eligible requests check the response cache. On a miss, a router picks the small or the large model. The small model's answer goes through a check, and a failed check escalates to the large model. Both models read the cached prefix. Work that can wait skips all of this and goes to the batch lane.

**1. Prompt caching.** The provider stores the processed prefix, and later calls that begin with exactly the same tokens pay a reduced price for them. With a 90% hit rate the prefix costs 21.5% of what it did. Applied to support, drafts and tagging, that saves \$110,900. The model and its answers stay the same, and latency improves. The work is moving the date and the customer's name to the end of the prompt.

**2. Batch.** The nightly summaries go through the provider's batch interface: submit a file of requests, collect results within a day, pay half. Saving: \$30,000. The cost is latency measured in hours and no streaming, which a job that runs at night never needed.

**3. Trim context.** Rerank the retrieved chunks and send the top 4, 1,200 tokens where there were 2,400. In reply drafts, strip quoted reply chains and signatures with code, which takes the thread from 6,000 tokens to 4,000. Saving: \$33,600. The risk is dropping the chunk that held the answer, so the eval tracks whether the answer-bearing chunk is still in the top 4.

**4. Response cache.** For questions with no account data ("how do I export my data?"), look for a stored answer to the same or a very similar question. Assume 15% of support requests are served this way. Saving: \$13,200. A semantic cache can match a question that is similar and still different, so the threshold is strict, and the key includes the knowledge base version, so a changed article empties its entries.

**5. Small model first.** Ticket tagging moves to the small model, and the 5% with low confidence go to the large one: \$16,100. In support, the router sends 60% of requests (order status, how-to questions) to the small model, and 10% of those escalate: \$32,800. Together \$48,900. An escalation pays for both models. On cost alone the cascade wins until 83% escalate. Quality and latency set the real limit much earlier.

**The ladder.** \$110,900 + \$30,000 + \$33,600 + \$13,200 + \$48,900 = \$236,600. Take off \$8,000 a month of new running costs (cache store, embeddings, router, eval runs) and the net is \$228,600, or 57%. The bill lands near \$171,400. The first three rungs give \$174,500, so the two riskier levers need to add only \$33,500 of the \$62,100 they offer. That slack is what lets a feature owner say no to one of them.

**Expect this follow-up:** "How does the small model know its answer is wrong?" It doesn't, reliably, so I do not lean on its own stated confidence. The check uses signals from outside the model: the intent the router assigned, the retrieval score, and whether the answer quotes a retrieved chunk. For tagging, the threshold is calibrated on labelled tickets. And 2% of small-model answers are re-run on the large model in the background and compared, which shows drift before users do.

**Say this out loud:** "Cache the prefix and batch the overnight work first, because neither changes the model. Then trim, cache answers and try the small model first, each behind a check. The rungs add up to \$236,000, and I need \$200,000."

## Step 5: Define the evals: prove quality held

![AI system design interview step 5, LLM evals for cost optimization: a blind taste test where a judge compares the old path and the new path on the same 2,000 requests, with a gate of no more than one point worse and a zero gate on cached answers that contain account data](images/07-step5.jpg)

"Without a visible quality drop" is a measurement claim. The eval has to be precise enough to detect the drop you agreed not to cause.

**Size the eval to the margin.** Say the old path passes 90% of cases. Compare two separate samples of 500 and the 95% interval on the difference is about plus or minus 3.7 points. A 2-point drop would pass unseen. Now run both paths on the same 2,000 requests and compare them pair by pair. If they disagree on 6% of cases, the interval is about plus or minus 1.1 points. Paired comparison on the same inputs is what makes a 1-point margin testable.

**One test per lever.** Prompt caching: the reordered prompt is a prompt edit, so it runs the regression set like any other edit. Batch: results arrive before the morning deadline. Trimming: the answer-bearing chunk is in the top 4. Response cache: on a labelled set of question pairs, how often does a hit return an answer to a different question? Cascade: paired quality on the routed traffic, plus the escalation rate.

**The gate at zero.** A cached answer must never contain account data or cross tenants. Test it with code: send 500 planted personal questions ("what is my balance?") from two tenants and assert zero cache writes and zero hits.

**Online.** Keep 5% of traffic on the old path for the whole quarter as a holdout. Compare resolution rate, repeat contacts and hand-offs to people. Track cost per resolved conversation and not only cost per request. A support request goes from 3 cents to about 0.7 cents, a saving of 2.3 cents. If a person handling a ticket costs \$5, one extra hand-off in about 200 requests wipes out the saving on that feature.

**Expect this follow-up:** "The offline evals pass. Two weeks later the support team says answers feel worse. What now?" First check the holdout: if the 5% on the old path shows the same dip, the cause is elsewhere. If only the new path dipped, each lever has its own switch, so turn them off one at a time on a slice of traffic and see which one moves the metric. Usual suspects are a new intent the router sends to the small model and stale cache entries. Then add the reported cases to the eval set.

**Say this out loud:** "I compare old and new on the same 2,000 requests, which can see a 1-point drop. Zero cached answers may contain account data. A 5% holdout stays on the old path all quarter."

## Step 6: Name the failure modes: how the bill creeps back

![AI system design interview step 6, failure modes of LLM cost optimization drawn as a whack-a-mole game: a broken prompt prefix, a stale cached answer, router drift, a late batch job and traffic growth, each caught by an alert](images/08-step6.jpg)

Cost failures are quiet. Nothing returns an error. The invoice is just higher next month, or an answer is slightly wrong. Name each one, how you detect it and what happens instead.

**The prefix breaks.** Someone adds a timestamp to the top of the system prompt. The cached share falls from 90% to zero, every answer still looks fine, and the bill rises by about \$3,700 a day. Detect it twice. A test in CI renders the prompt for two different users and asserts the first 5,000 tokens are identical. And an alert fires when the cached-token share of a feature drops.

**A cached answer goes stale or wrong.** The article changed, or the question was similar and still different. The knowledge base version in the key handles the first case (Recipe 6 covered change events). Entries also expire, and a thumbs-down on a cached answer evicts it.

**Router drift.** A new product launches, its questions look simple, and the router sends them to the small model, which has never seen the product. The 2% background comparison and an alert on the escalation rate catch it.

**The batch misses its window.** Give every job a deadline. Items not back by then are sent through the normal path at full price, and someone is told.

**Growth and new features.** Traffic grows, or a new feature ships with a 20,000-token prompt, and the invoice goes up while every lever still works. Report unit costs, and give each feature a monthly budget at the gateway.

**Expect this follow-up:** "The small model is rate limited for a day. What happens to users and to the bill?" The router fails over to the large model. Users see the same or better answers, a little slower. The cost is the cascade saving for that day, about \$1,600. That is the right direction to fail: towards quality and a known cost. A failed cache lookup is treated the same way, as a miss.

**Say this out loud:** "Every lever fails towards the old, expensive path, and every one has an alert: cached-token share, escalation rate, batch deadline, and cost per request by feature."

## Step 7: Plan the rollout: the savings ladder, safest rung first

![AI system design interview step 7, rollout plan for LLM cost reduction drawn as a waterfall chart: a $400,000 monthly bill falls by $111,000 with prompt caching, $30,000 with batch, $34,000 with context trimming, $13,000 with response caching and $49,000 with a small-model-first cascade, to about $171,000 after new running costs](images/09-step7.jpg)

Finish with the order of work. Order the rungs by risk to the answer.

**Week 1: measure.** Tags on every call, the breakdown, and the baseline signed by finance. Build the eval sets while the data collects.

**Weeks 2 and 3: caching and batch.** Reorder the prompts, run the regression set, turn on caching one feature at a time and watch the cached-token share climb. Move the nightly jobs to batch. That is \$140,900, or 70% of the target, before any answer is produced differently.

**Weeks 4 and 5: trimming.** This is the first lever with an eval gate. With it the total is \$174,500.

**Weeks 6 to 10: response cache, then the cascade.** Each goes to 5% of traffic, then 25%, then everything outside the holdout, with the paired eval before each step and the online metrics after it. Ticket tagging goes first because it has labels and no customer reads its output directly.

**Who signs.** Finance signs the baseline and the method. Each feature owner signs their margin and holds the switch for their feature. Security signs the rule for what may be cached.

**Expect this follow-up:** "Traffic grew 30% during the quarter and the invoice says \$223,000. Did you hit the target?" Yes, and this is why the baseline was agreed in week 1. Without the changes, 30% more traffic would have cost \$520,000. At baseline traffic the bill is about \$171,000, a 57% cut, and the cost per request of each feature shows the same thing. I would report all three numbers and let finance choose the headline.

**Say this out loud:** "Caching and batch first, for 70% of the target with no change to the model. Then trimming, the response cache and the cascade, each at 5%, 25% and full traffic, with a holdout and a switch per feature."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "A contract review tool costs \$400,000 a month in model APIs. Each contract is about 60,000 tokens, lawyers ask around 20 questions per contract, and the customer's compliance team has approved exactly one model version. Cut the bill in half."

The twist removes two of today's rungs. Only one model is approved, so the cascade is gone. And every contract is different, so cached answers are rare. Check two things when you finish. Did you notice that the repeated prefix is now the contract itself, sent 20 times, and design the cache around the document? And did you find work that can move to batch, such as running a standard list of questions when a contract is uploaded?

## LLM cost optimization FAQ

### How do you reduce LLM API costs?

Measure first: tag each call with its feature and split the bill into input and output tokens. Then apply the levers in order of risk: prompt caching, batch for work that can wait, shorter context, response caching, and a small model for easy requests. Test quality before and after each one.

### What is prompt caching?

The provider stores the processed start of a prompt, and later requests that begin with exactly the same tokens pay less for that part. It lowers cost and latency and leaves the model's answers alone. It only works if the stable text comes first.

### What is the difference between prompt caching and a response cache?

Prompt caching reuses the model's work on a repeated prompt prefix, and the model still writes a fresh answer. A response cache, exact or semantic, returns a stored answer and skips the model. It saves more per hit and can return a stale or mismatched answer.

### What is a model cascade, or LLM routing?

A router sends each request to the cheapest model likely to handle it. In a cascade the small model answers first and a check decides whether to escalate to the large one. An escalated request pays for both models.

### When should you use a batch API?

When nobody is waiting for the answer: nightly summaries, backfills, re-labelling and eval runs. Providers usually discount batch work in exchange for results within hours.

### How do you prove quality did not drop after cutting LLM cost?

Agree a metric and a margin per feature. Run the old and new paths on the same sampled requests and compare them pair by pair, then keep a small holdout on the old path in production.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 15](../../3-serving-and-cost/15-voice-agent-latency/README.md) · [Recipe 17 →](../../3-serving-and-cost/17-batch-pipeline/README.md)
