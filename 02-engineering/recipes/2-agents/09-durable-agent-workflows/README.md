# Recipe 09: Design an Agent That Reconciles Invoices Against Purchase Orders

[All recipes](../../README.md) · Agents · [Also on Substack](https://priyankavergadia.substack.com/p/design-an-agent-that-reconciles-invoices)

**▶ [Run the app for this recipe](../../../../apps/09-durable-agent-workflows/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design an agent that reconciles supplier invoices against purchase orders with durable execution, checkpoints and idempotency keys](images/01-cover.jpg)

## The interview question

> "Design an agent that reconciles supplier invoices against purchase orders. One run can take hours and touch four systems."

**The short answer:** put the agent inside a durable workflow. Each invoice gets its own workflow, and every model call and tool call is a step whose result is saved before the next step starts. After a crash the run resumes from the last saved step and does not start again. Every write carries an idempotency key built from the invoice and the step, so a write that is sent twice happens once. Failed calls retry with backoff, and an invoice that keeps failing is parked for a clerk with its full history.

## The whole answer on one page

![One-page AI system design interview answer for an invoice reconciliation agent: clarify the three-way match, failure numbers, run journal and idempotency key, durable workflow architecture diagram with retry path, crash-test evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify what a run is, what the agent may write and what must never happen

![AI system design interview step 1, clarify requirements for an invoice reconciliation agent: three-way match of purchase order, goods receipt and invoice, a run of 3 hours 20 minutes, invoices that wait days, and no duplicate payments](images/03-step1.jpg)

Start the same way as Recipe 1: who is this for, what is the task, and what does a wrong result cost? Then ask the question that this prompt hides: what is a run?

The users are the AP clerks and the controller who signs off on payments. The task: for each supplier invoice, find the purchase order and the goods receipts, decide whether they agree within tolerance, and then either approve the invoice for payment, hold it, ask the supplier a question or hand it to a clerk.

Ask what a run is. Assume it is the nightly batch: every invoice that arrived today, about 4,000 of them, finished before the clerks start in the morning. Then ask how long one invoice can stay open. Days: it may wait for goods that have not arrived, for a supplier's reply or for a person's approval. So there are two clocks, and the design has to survive interruptions on both.

Ask which four systems, and which of them the agent writes to. Assume the AP inbox (invoices come in, supplier messages go out), the ERP, which is the finance system of record (purchase orders, the supplier list, vouchers), the warehouse system (goods receipts) and the payment platform (payment instructions). Extracting the invoice fields was Recipe 4's topic.

Now rank the ways it can be wrong. An invoice left for a clerk costs nothing new. A wrong match pays for goods that never arrived. And a duplicate payment sends real money out twice: it usually comes back as a credit after weeks of chasing, and it is a control failure that auditors write up. So the never list is short. Never pay an invoice twice, never post the same voucher twice, and never lose track of an invoice halfway.

Leave out of version one: invoices with no purchase order and changes to supplier bank details.

**Expect this follow-up:** "Three-way matching is a rules problem. Why is this an agent at all?" Most of it is rules, and I would build it that way: an exact match in code handles the clean invoices with no model call. The agent takes the rest, where the purchase order number is missing or mistyped, the invoice bills in cases and the order was in units, the delivery was partial, or a freight line was added. Those need search and judgement. The durable workflow is needed either way, because the rule path makes the same writes.

**Say this out loud:** "Before I design anything: is a run one invoice or the nightly batch, and which of the four systems does the agent write to? I'll assume any step can run twice and design so that a payment can't."

## Step 2: Estimate the steps, the failures and the cost of a repeated payment

![AI system design interview step 2, capacity and failure estimation for a long-running agent workflow: 4,000 invoices a night, 12 steps each, 48,000 steps, 48 failed steps every night, and a restart at hour 2 that repeats 2,040 payments worth $12M](images/04-step2.jpg)

Do the usual load and cost estimate. Then find the number that picks the design. Today it is how many steps fail in a normal night.

Load first. 4,000 invoices a night. Assume 70% pass the exact match in code (2,800) and 30% go to the agent (1,200). The rule path takes 9 steps, from loading the invoice to posting the voucher and creating the payment instruction. The agent path averages 19, because it searches and reads more. That is 2,800 x 9 + 1,200 x 19 = 48,000 steps a night, 12 per invoice.

Why hours? Each invoice needs about 6 ERP calls, so 24,000 a night. Assume the ERP limits this integration to 2 calls a second. 24,000 / 2 = 12,000 seconds, which is 3 hours 20 minutes. More workers won't help, because the limit belongs to the ERP.

Now the deciding number. Assume 99.9% of steps succeed, which is generous for calls to four enterprise systems. 0.1% of 48,000 is 48 failed steps every night. The chance of a night with no failure at all is 0.999 to the power 48,000, which is zero for practical purposes. Even at 99.99% per step, a clean run happens on 0.8% of nights, about one in 120. Add deploys and machine restarts. Failure is the normal case, so a run has to resume from where it stopped.

What does restarting cost? About 3,400 invoices a night end in a payment (2,800 from the rule path and 600 the agent resolves). At an average of \$6,000, that is \$20.4M a night. A restart from the top at hour 2 has already sent 60% of them: 2,040 payments, \$12.2M, all sent again.

The quiet version is worse because nobody notices it. Of 3,400 payment calls, 3.4 fail on an average night. Assume a quarter of those are timeouts where the request did arrive and only the reply was lost. A blind retry of those pays twice: 0.85 a night, 19 a month, about \$112,000. For comparison, the model bill is about 19 cents per agent invoice (8 calls of 6,000 tokens in and 400 out, at example prices of \$3 and \$15 per million tokens), or \$5,100 a month. Repeated payments would cost 22 times that.

**Expect this follow-up:** "Your 99.9% is invented. What if these systems are more reliable than that?" The conclusion barely moves. At 99.99% there are still about 5 failed steps a night, and deploys interrupt a three-hour run whatever the systems do. The design would flip for a short job: a single invoice that finishes in a minute can simply be retried whole, with no checkpoints, as long as every write in it is idempotent. So checkpointing depends on how long the run is. Idempotent writes are needed at any length.

**Say this out loud:** "48,000 steps at 99.9% is 48 failures a night, so I'm designing for a run that is interrupted every night. It resumes from a checkpoint, and every write is safe to send twice."

## Step 3: Map the four systems, the run journal and the idempotency key

![AI system design interview step 3, data and state for a durable agent workflow: AP inbox, ERP, warehouse and payments with read and write access, a run journal that checkpoints every step, and an idempotency key built from the invoice ID and the step](images/05-step3.jpg)

In other recipes this step lists sources and owners. Today it has three parts: what the agent reads and writes in each system, where its own state lives, and what identifies a write.

**Reads and writes.** The agent reads invoices from the AP inbox, purchase orders and supplier records from the ERP, and goods receipts from the warehouse system. It writes in three places: a voucher and a status in the ERP, a payment instruction in the payment platform, and a message to the supplier through the AP inbox. Reads can be retried freely. Writes can't.

**The run journal.** The agent's state is the list of steps it has completed and what each one returned: this purchase order, these receipts, this model reply. Keep that list in a durable store and append to it after every step, before starting the next. This is the checkpoint. Large items such as the invoice PDF go to object storage, with a reference in the journal.

**The idempotency key.** Every write carries a key that names the business action: the invoice ID plus the step, such as INV-88412:pay. The receiving system remembers the key. When the same key arrives again it returns the first result and does nothing new. Build the key from the business identity and never from a random value made per attempt, because a retry would then carry a new key and count as a new payment.

Two details show you have built this. Keys expire: many payment APIs keep them for about a day, so a retry after that window is a new payment. Keep the retry window shorter than the key's life, and keep the old AP control as a second line, a check for the same supplier, invoice number and amount. And the payload must be identical on a retry. The amount comes from the ERP's data and is computed in code, as on Recipe 3. The model never supplies it.

The journal holds supplier names, amounts and bank references. Encrypt it and give it the ERP's access rules. Finance will also want it as the audit trail.

**Expect this follow-up:** "The ERP's API has no idempotency key. What do you do?" Put the key in a field the ERP does store, such as the voucher's external reference, and query by that reference before posting. If the ERP can enforce uniqueness on that field, turn it on. Check-then-write has a gap between the check and the write, so close it from our side: one workflow per invoice ID, so nothing else is posting for that invoice. Then run a nightly query that counts vouchers per reference, which catches whatever got through.

**Say this out loud:** "Reads can repeat. Every write carries a key made from the invoice ID and the step, so the second attempt returns the first result. Which of these four systems accept an idempotency key today?"

## Step 4: Draw the request path (the durable workflow architecture)

![AI system design interview step 4, architecture diagram for durable execution of an agent: invoice batch, workflow engine with a state store that checkpoints every step, worker running the agent loop with recorded LLM calls, tool gateway, AP inbox, ERP, warehouse and payments, idempotency key on every write, retry with backoff and a parked queue for a clerk](images/06-step4.jpg)

Now draw the architecture. The agent loop from Recipe 7 is still here. What is new is the workflow engine around it, which owns the state, the retries and the waiting.

**One workflow per invoice.** A scheduler lists tonight's invoices and starts one workflow for each, with the workflow ID built from the supplier and the invoice number. The engine refuses to start a second workflow with an ID that already exists, so a batch that is triggered twice does nothing the second time. Don't run the batch as one giant workflow: 48,000 steps at about 3 journal events each is 144,000 events, and engines cap the history of a single workflow (Temporal's limit is about 50,000 events).

**Durable execution.** A workflow engine (Temporal, AWS Step Functions, Azure Durable Functions and Restate are examples) saves each step's result to its state store. When a worker dies, another worker picks the workflow up and replays the journal: steps that already finished return their saved result without running again, and execution continues from the first step that has no result. The promise is that a step runs at least once. A worker can finish a call and die before the result is saved, and then the step runs again. That gap is the reason for the keys in step 3.

**The agent loop, as recorded steps.** The rule match runs first. If it fails, the agent loop starts: the model picks a tool, the tool runs, the result goes back. Each model call and each tool call is a step in the journal. If a resumed run asked the model again, it could choose a different action and the saved history would no longer fit. So the reply is recorded once and reused, and the prompt and model version are pinned for the life of the run. Tool calls go out through yesterday's gateway.

**The model proposes, a fixed sequence writes.** The agent's tools only read: purchase orders, receipts, similar invoices. The loop ends with one structured proposal: match, hold, ask the supplier or send to a clerk, with the line mapping and a reason. Code checks it against the tolerances and the totals, then runs the writes in a fixed order with the most reversible first: voucher in the ERP (it can be reversed), payment instruction (it can be cancelled until the bank cutoff), supplier message last (it can't be recalled).

**Retries.** Sort errors into two kinds. A timeout, a 429 or a 503 is retried with exponential backoff and jitter: 2 seconds, then 4, 8, 16 and 32, each with a random offset so 4,000 workflows don't retry in step. A 400 or "purchase order closed" is a business error. It is not retried: it goes back to the model as a tool result or straight to a clerk. After 5 tries the invoice is parked in a queue for a clerk with its journal attached, which is the dashed path. Calls to the ERP share one rate limiter set at 2 a second. When the ERP is down, a circuit breaker pauses every ERP step, so an outage makes 4,000 workflows wait and does not use up their retries.

**Waiting.** A payment above \$25,000 needs a person's approval, and a held invoice waits for goods. The workflow sleeps on a durable timer or waits for a signal, with no process held open, and wakes when the approval or the receipt arrives. Anything read before a wait is stale after it, so the workflow reads the purchase order and the voucher status again before it writes.

**Expect this follow-up:** "Why a workflow engine? A queue and a status column in Postgres would do this." For a fixed pipeline of five steps it would, and I'd choose it: less to operate. But each thing you add (a status per step, saved results, timers for waits that last days, retry policy, versioning for runs that are in flight during a deploy) is a piece of a workflow engine. With an agent the number of steps isn't known in advance, which is where the status column stops fitting. The engine's price is a new dependency and the rule that workflow code must be deterministic.

**Say this out loud:** "One workflow per invoice. Every model call and tool call is a saved step, so a crash resumes from the last one. The model proposes an outcome, and code runs the writes in a fixed order, each with an idempotency key."

## Step 5: Define the evals, starting with a crash at every step

![AI system design interview step 5, evaluation of a durable LLM agent workflow: crash testing by killing the worker at every step, 6,000 crash runs, a ledger check with zero duplicate payments, and a golden set of 1,000 past invoices with wrong matches under 0.5%](images/07-step5.jpg)

Start with the thing that must never happen, and test it by breaking the system on purpose. Match quality comes second.

**The crash suite.** Take 500 past invoices and run them in a sandbox where the four systems are fakes that record every write. For each invoice, run it once for every step boundary and kill the worker at that boundary: about 6,000 runs. Then run 1,000 more where a write succeeds and the reply is dropped, so the workflow sees a timeout.  The check is a count in the fakes' ledgers, done in code: each invoice has at most one voucher and at most one payment, the totals equal a clean run, and no invoice is left without a final status. The target is zero duplicates and zero lost invoices. One of either blocks the release.

**The replay test.** Before every deploy, replay saved journals from production against the new workflow code. If the new code would take a different path through an old journal, runs that are in flight will break on resume.

**Match quality.** A golden set of 1,000 past invoices from the agent path, each with the outcome the clerk chose. Report two numbers together. The share the agent resolves the way the clerk did, with a target of 50% resolved without a person. And the share of wrong matches, where the agent said match and the clerk did not: under 0.5%, because a wrong match pays money. When the agent is unsure, the right answer is a clerk.

**In production.** A reconciliation query runs every night against the ERP and the payment platform directly, and does not read the workflow's own state: payments per invoice (never more than one), and total paid against total vouchers approved. Track invoices open past their deadline and the size of the parked queue.

**Expect this follow-up:** "Your crash tests run against fakes. How do you know the real ERP behaves like your fake?" Two ways. Contract tests against the vendor's sandbox for the behaviours the design leans on: send the same key twice, send a write and drop the connection, post a voucher with a reference that exists. Build the fakes from those recorded responses. And don't rely on tests alone: the nightly reconciliation query is the check that still works when the real system does something no test covered.

**Say this out loud:** "I'd kill the worker at every step boundary in a sandbox and count payments per invoice in the fake ledger. The gate is zero paid twice and zero lost. Match quality is measured after that."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of a long-running agent workflow: crash mid-step, a timeout where the payment went through, stale data after a long wait and an invoice that always fails, each with a mitigation such as checkpoint resume, same-key retry and a retry limit](images/08-step6.jpg)

Walk through what breaks. For a long run, ask it at every step: what if this stops here, and what if it happens twice?

**Crash mid-step.** The worker dies after the payment call is sent and before the result is saved. On resume the step runs again with the same key, and the payment platform returns the first result.

**Timeout, but it went through.** The same case seen from the network. The answer to an unknown outcome is always the same: retry with the same key, never with a new one. For a write that has no key and no way to look it up, such as an email, flip the guarantee. Save the intent first and send at most once. If the outcome is unknown, don't resend: ask a person.

**Stale after a long wait.** An invoice waits two days for approval. In that time the purchase order was amended, or a clerk paid the invoice by hand. Read again before writing, and treat "already paid" as success.

**An invoice that always fails.** A malformed record fails the same way every time. After 5 tries it is parked for a clerk, and business errors are not retried at all.

**Half done.** The voucher is posted and the payment step can't complete. No transaction spans four systems, so this is a saga: a sequence of steps where each one has an action that undoes it. Order the steps so that every state in between is one the business recognises (approved and unpaid is normal in AP), and keep the irreversible step last.

**A deploy during the run.** New code meets old journals. Version the workflow and let runs in flight finish on the code they started with.

**Expect this follow-up:** "The voucher is posted and the payment instruction fails for good. What state is the invoice in, and who knows about it?" It is approved and unpaid, which is a real state in the ERP and nothing is corrupt. Go forward first: keep retrying while the failure is transient. If it is permanent, for example the supplier's bank details were rejected, park the invoice for a clerk with the journal, and leave the voucher in place because the decision to approve was right. Reverse the voucher only when the match itself was wrong. The reversal is a new entry with its own key, since accounting records are corrected and never deleted.

**Say this out loud:** "When I don't know whether a write happened, I send it again with the same key. And I've ordered the writes so that stopping after any one of them leaves a state finance already has a name for."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for an invoice reconciliation agent: shadow mode with clerks deciding, holds and supplier queries, a release gate at zero duplicate payments, vouchers for 20 suppliers, payments under $10,000 and a pause switch](images/09-step7.jpg)

Finish with how this reaches production. The dial here is which writes the agent is allowed to make, and money comes last.

Start in shadow mode for 4 weeks. The agent reads, proposes an outcome for every invoice and writes nothing. Clerks work as usual, and you compare. This gives match-quality numbers on live data.

Then switch on writes in order of risk. First holds and supplier queries, which are easy to undo. Then, once the crash suite and the nightly reconciliation show zero paid twice, vouchers for 20 suppliers whose purchase orders are clean. Payment instructions come last and start under \$10,000. Anything above \$25,000 keeps a human approver for good.

The stop control is a pause and not a kill. Pausing stops new writes, and runs in flight park at their next write step with their journals intact. Resume continues them. Killing them would create the half-finished invoices this design exists to prevent. Month-end close is the same case: finance freezes postings for a few days and the workflows wait.

Name the sign-offs. The controller owns the tolerances and the payment limits. Internal audit will ask about segregation of duties: the identity that posts a voucher must not be the one that approves its payment, so the agent has its own service account with a narrow role, and a person approves above the limit. The ERP owner grants the rate limit, and treasury owns the payment platform.

**Expect this follow-up:** "The controller says no AI will ever create a payment. Now what?" Accept it and stop one step earlier. The agent posts the voucher as recommended for payment, and the existing payment run, released by a person, pays it. Almost nothing in the design changes: the voucher is still a write that must not happen twice, and the run still takes hours. After three months, bring back the count of vouchers people changed and the count paid twice, and let the controller decide.

**Say this out loud:** "Shadow first, then reversible writes, then vouchers for a few suppliers, and payments last under a limit. The off switch pauses runs at their next write and loses nothing."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Design the same agent for a customer whose bank accepts payments only as one file, uploaded once a day. There is no payment API and no idempotency key."

The twist is that the most dangerous write is now a batch file that the receiver will not deduplicate for you. Check two things when you finish. Where is the single place that decides which payments go into today's file, and what stops one invoice from appearing in two files? And when the upload times out, how do you find out whether the bank has the file before anyone sends it again?

## Durable execution and idempotency FAQ

### What is durable execution?

Durable execution means a program's progress is saved step by step, so that after a crash it continues from the last completed step and does not start over. A workflow engine records each step's result and replays that record on restart.

### What is an idempotency key?

It is an identifier sent with a write so the receiver can recognise a repeat. The first request with a key is carried out and its result stored. Later requests with the same key return the stored result and change nothing.

### How do you checkpoint an LLM agent's state?

Treat each model call and each tool call as a step and save its result before the next one begins. On resume, completed steps are read from the saved record, including the model's earlier replies, so the agent does not decide differently the second time. Workflow engines do this, and agent frameworks such as LangGraph have checkpointers.

### Can a workflow engine guarantee exactly-once execution?

Not for calls to other systems. A step can complete and the worker can die before saying so, and the step will then run again. The practical guarantee is at-least-once execution plus idempotent writes, which together give the effect of once.

### What is retry with exponential backoff and jitter?

After a transient failure the caller waits before trying again and doubles the wait each time, with a random offset added so many callers don't retry at the same moment. Errors that will never succeed, such as a validation error, are not retried.

### What is the saga pattern?

A saga is a way to complete work across several systems without one shared transaction. The work is a sequence of steps, each with a compensating action that undoes it. If a later step fails for good, the earlier steps are undone in reverse order or handed to a person.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 08](../../2-agents/08-tool-gateway/README.md) · [Recipe 10 →](../../2-agents/10-agent-memory/README.md)
