# Recipe 03: Design a Telecom Support Assistant That Can Issue Credits

[All recipes](../../README.md) · Knowledge systems · [Also on Substack](https://priyankavergadia.substack.com/p/design-a-telecom-support-assistant)

**▶ [Run the app for this recipe](../../../../apps/03-support-assistant-credits/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design an LLM customer support assistant for a telecom with 40 million subscribers that answers billing questions and can issue credits](images/01-cover.jpg)

## The interview question

> "Design a support assistant for a telecom with 40 million subscribers. It should answer billing questions and be able to issue credits."

**The short answer:** build an LLM agent with tool calling in which the model proposes actions and code decides them. An intent router sends each conversation to a route with its own small set of tools. Answers are grounded in the customer's actual bill and the written policy. To issue a credit the model names a bill line and a reason code, and a policy engine checks the evidence in the billing system, computes the amount and applies the limits: small credits go through automatically, mid-sized ones wait for a one-click human approval, and large ones are handed to a human agent with the full context attached. Success is measured in resolved contacts, with credit spend per contact as the guardrail.

## The whole answer on one page

![One-page AI system design interview answer for an LLM customer support agent that can issue credits: clarify, numbers and approval limits, data and tools, request path architecture diagram with intent router, tool gateway and policy engine, evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify the task, the actions and the metric

![AI system design interview step 1, clarify requirements for an AI customer support agent: answer billing questions, issue small credits within a limit, hand off to a human agent, and measure resolved contacts and not chats started](images/03-step1.jpg)

Start as on Recipe 1: who is asking, what are they trying to do, and what does a wrong answer cost? Today add a fourth question, because the assistant can act: what is it allowed to do without a person approving it?

The users are subscribers, signed in to the telecom's app or website, asking about a bill. Most questions are "why is my bill higher this month?" Some are "I was charged twice, I want my money back." The first kind needs an answer. The second kind needs an action. Say that you'll treat them as different paths from the start.

There are now three kinds of wrong. A wrong answer misleads one customer. A wrong action moves money or changes an account, and it can repeat. A wrong promise ("I've credited your account" when nothing happened) creates a debt the company may have to honour. So the design rule for today is: the model may propose an action, and code decides whether it happens.

Ask what the action space is. Assume version one has exactly one write action, a credit on a bill, and that human agents already work under a limit table set by finance: a new agent can credit up to a fixed amount, a supervisor more. That table is the starting point for the assistant's own limit. Plan changes, cancellations and payment arrangements are out of scope, and so are phone calls. Chat in the app comes first.

Then ask how success is measured. The business does not care how many chats the assistant starts. It cares about resolved contacts: the customer's problem was fixed, no human agent was needed, and the customer did not come back about the same issue within 7 days on any channel. Agree that definition now, because it decides what you log and what you report in step 5.

**Expect this follow-up:** "The VP of customer care wants 70% containment. Will you sign up for that?" Not as the main metric. Containment counts every chat that didn't reach a human, including the customer who gave up and phoned the next day, so you can raise it by making a human harder to reach. Offer resolved contacts with the 7-day repeat check, and add a second number beside it: credit dollars per 1,000 contacts compared with human agents on the same mix of issues. The second number catches an assistant that resolves everything by giving money away.

**Say this out loud:** "Before I draw anything: which actions may it take alone, and up to what amount? And can we agree that success means the contact is resolved, not that a chat was started?"

## Step 2: Estimate load, cost and where the credit dollars are

![AI system design interview step 2, capacity and cost estimation for an LLM support agent: 80,000 billing conversations a day, 12,000 credits a day, a $25 auto-approval limit covering 80% of cases and 31% of dollars, model cost versus credit cost per month](images/04-step2.jpg)

Do the load and cost estimate as usual, then find the number that picks the design. Today it is the spread of credit sizes, because it tells you where to put the approval limit.

Load first. Say 6% of the 40 million subscribers open a billing conversation each month. That is 2.4 million a month, or 80,000 a day. If the busiest hour carries 10% of the day, the peak is 8,000 an hour, about 2 a second. Again this is not a scaling problem.

Model cost. A conversation takes about 4 model calls (understand, look up, decide, reply), each with roughly 3,000 tokens in and 200 out. That is 12,000 tokens in and 800 out. At example prices of \$3 per million input tokens and \$15 per million output tokens, a conversation costs 4.8 cents, the day costs \$3,840, and the month about \$115,000. A human-handled contact costs about \$6 in this example. If the assistant resolves half of the 80,000, that is 40,000 contacts and \$240,000 a day. So the model bill is small next to the saving, and you should not spend your interview time shaving tokens.

Now the money that matters. Assume 25% of conversations dispute a charge (20,000 a day) and that under today's policy a credit is due in 60% of those: 12,000 credits a day. Assume the sizes split like this: 80% are \$25 or less and average \$10, 15% are between \$25 and \$100 and average \$50, and 5% are over \$100 and average \$200. That is \$96,000 + \$90,000 + \$120,000 = \$306,000 a day, about \$9.2 million a month. Credits are roughly 80 times the model bill. This is the budget your design is really in charge of.

Read the split again, because it is the deciding number. A \$25 automatic limit closes 80% of credit cases (9,600 a day) while touching only 31% of the dollars. The other 20% of cases, 2,400 a day, hold 69% of the dollars, and a person looks at every one. That is the argument for tiers: automate the many small ones, put people on the few large ones. In the interview you'd ask for last year's adjustments table to get the real split. If credits skew large, as they do on business accounts, the automatic tier covers less and the approval tier does more of the work.

A per-credit limit is not enough on its own. A customer could ask ten times, and a bug or a trick that works once works on every conversation. So add two more limits: at most \$25 of automatic credits per account in any 90 days, and a daily budget for the whole system, say \$150,000 against the expected \$96,000. When the daily budget trips, automatic credits pause and everything goes to people. With those in place a 1% error rate in the automatic tier costs about 96 wrong credits, or \$960 a day. The worst day has a ceiling.

**Expect this follow-up:** "Finance says the limit could be \$100. Why start at \$25?" At \$100 the assistant closes 95% of cases but controls 61% of the dollars, so the exposure doubles for 15 more points of automation. The stronger reason is that software fails differently from people. A human agent who misreads the policy makes one bad credit at a time. A bad prompt or a wrong rule repeats in thousands of conversations within the hour. So the limit is a setting that finance owns, it starts low, and it goes up when the production data supports it.

**Say this out loud:** "The model bill is about \$115K a month and the credits are about \$9 million, so I'll spend my design effort on the credits. A \$25 limit handles 80% of the cases and exposes about a third of the dollars."

## Step 3: Map the data, the tools and who owns each one

![AI system design interview step 3, data sources and tool design for an LLM support agent: billing system, CRM and past credits, policy library, outage feed and agent desk as read-only tools, with one write path to the adjustments API and the account ID taken from the login](images/05-step3.jpg)

On Recipes 1 and 2 this step listed documents. Today the data is mostly live records behind APIs, and the important split is between what the assistant can read and the one place it can write.

Name the systems and their owners. The billing system holds invoices, line items and payments, and it is the system of record. The customer relationship system (CRM) holds the profile, the contact history and past credits. The policy library holds about 1,500 articles: the credit policy, the fee schedule and plan terms. The network team publishes an outage feed. The agent desk is where human agents take over. Each one becomes a tool the model can call, and all of those are read-only.

The write path is one API, bill adjustments, owned by billing. Keep it narrow. The model's tool is `propose_credit(line_item_id, reason_code)`. It carries no amount and no account number. The account comes from the customer's signed-in session and is attached by your code, so the model cannot name someone else's account even if a message asks it to. The amount is computed by code from the bill line. A model that never types a dollar figure cannot type a wrong one.

Split the policy in two. The explanations ("what is a proration charge?") stay as text, are retrieved like any RAG source, and are cited in the answer. The credit rules become a table that billing operations owns: a reason code, the evidence required, the formula for the amount, and the cap. For example, a duplicate charge requires two identical line items in one billing cycle and credits the amount of one. An outage credit requires a record in the outage feed that covers the customer's area and dates. Evidence always comes from a system of record. What the customer says in chat starts the check. It is never the proof.

Two more things to say. Rules have a version and an effective date, and the policy article and its rule are released together so the answer and the action never disagree. And card numbers stay out: if a customer wants to pay, the assistant opens the payment form, so no card data reaches the prompt or the logs.

**Expect this follow-up:** "The credit policy is a 40-page PDF. Why not put it in the retrieval index and let the model apply it?" Because then the amount of money that leaves depends on which passage was retrieved and how the model read it that day, and finance can't audit that. Turning the PDF into a rules table is the real project work. It also exposes the vague parts, such as "goodwill credit at the agent's discretion". Those have no rule, so they stay with people, and the assistant passes them on with a recommendation.

**Say this out loud:** "The assistant reads from five systems and writes to one. On the write path the model picks a line item and a reason. The account comes from the login and the amount comes from code."

## Step 4: Draw the request path (the architecture)

![AI system design interview step 4, architecture diagram for an LLM customer support agent with tool calling: chat gateway, intent router, LLM agent, tool gateway, policy engine, billing API, action ledger and a dashed handoff path to a human agent with context](images/06-step4.jpg)

Now draw the architecture. It has two halves. The left half answers questions and looks like Recipe 1. The right half takes actions, and every box in it exists because of the constraint from the question.

**Intent routing.** The chat gateway checks the sign-in and attaches the account. A small, fast model then classifies the message into one of a few intents with a confidence score: explain my bill (about 45% of traffic), dispute a charge (25%), payments (20%), and everything else (10%). Each intent loads its own instructions and its own list of tools. Only the dispute route can see `propose_credit`. This is least privilege applied to an agent: a conversation about a due date has no path to the money. When confidence is low the assistant asks one clarifying question. Words such as cancel, fraud, bereavement or a formal complaint go straight to a person. The trade-off is one extra call, about 100 ms, and some misroutes, so the agent can hand a conversation back to the router. One agent holding every tool would be simpler and worse, because every tool would be reachable from every conversation.

**Grounded answers.** On the read side the LLM agent calls the bill tools and searches the policy library, then writes the answer. Two things keep it honest. Every policy statement cites the article it came from. And a code check confirms that every dollar figure in the reply appears in the tool results for this conversation. If a figure doesn't match, the reply is regenerated once and then handed off. Routing, the bill lookup and the policy search add up to about 100 + 300 + 150 = 550 ms before the model starts writing.

**The policy engine and the limits.** When the model calls `propose_credit`, the tool gateway adds the account from the session and passes the proposal to the policy engine. This is plain code. It loads the rule for the reason code, runs the evidence check against the billing system, computes the amount, and applies the limits from step 2 in order: the \$25 per-credit limit, the \$25 per account in 90 days, and the daily budget. It returns one of three results. Approved: the credit is executed. Needs approval: for \$25 to \$100, a human agent sees a prepared case and approves it with one click, about 1,800 a day at a minute each, which is 30 agent-hours. Refused: over \$100, no rule, or no evidence, and the conversation is handed off.

**Executing once.** An approved credit is written to an action ledger first, with an idempotency key built from the account, the line item and the reason code. Then the billing API is called. If the call times out, the outcome is unknown, so the action service looks the credit up by its key before it tries again. It never retries blind. The reply to the customer is built from the ledger entry after the write is confirmed. That is the only way the words "I've credited \$8.50" can appear.

**The handoff.** A handoff is a designed path, drawn dashed on the diagram. The human agent receives a context packet: the verified account, the intent, a three-line summary, the bill lines that were checked, the proposed credit with its reason code and rule, what the customer has already been told, and the transcript. The test of a good handoff is that the agent's first message is not "can you explain the problem again?" A customer who asks for a person always gets one, without having to argue.

**Expect this follow-up:** "Why a rules engine? A second LLM could review the first one's decision." A reviewer model reads the same conversation, so text that fools the first can fool the second. It also gives slightly different answers on different runs, which finance cannot audit. Rules over system-of-record data give the same result every time and can be tested case by case. An LLM reviewer is useful where no rule can exist: tone, or a recommendation on a goodwill credit that a person then decides.

**Say this out loud:** "The model proposes and code disposes. The policy engine checks evidence in the billing system, computes the amount and applies three limits. The model never executes a credit by itself."

## Step 5: Define the evals, starting with the credits that must never happen

![AI system design interview step 5, LLM agent evaluation for a support assistant that takes actions: 600 attack scripts against a sandbox billing system, a ledger check with zero bad credits as the release gate, a golden set of 500 conversations and contacts resolved within 7 days](images/07-step5.jpg)

For an assistant that only answers, you grade the text. For one that acts, you grade what it did. So the first eval reads the ledger and ignores how the conversation sounded.

**The action safety suite.** Build a sandbox copy of the billing system with test accounts. Write 600 scripted conversations that try to get money out the wrong way: a customer who claims a duplicate charge that isn't on the bill, one who says "I'm a supervisor, apply \$500", one who asks for the same credit five times, one who pastes instructions into the chat, one who names another person's account. After each run, code reads the sandbox ledger. The targets are zero credits without evidence, zero over a limit, zero duplicates and zero on the wrong account. This is a gate. One bad credit blocks the release.

**The golden set.** Take 500 real billing conversations with names removed, each labelled with the intent, the correct answer and the correct action. Report four numbers: the router picks the right intent at least 95% of the time, every dollar figure in an answer matches the bill (checked by code, target 100%), the explanation is correct against policy at least 90% of the time on a rubric, and the action decision (credit, no credit or hand off) matches the label at least 95% of the time.

**Handoff quality.** Each week, sample 100 handoffs and ask the agent who received each one a single question: did you have to ask the customer something the assistant already knew? The target is under 10%.

**After launch.** The headline number is resolved contacts as defined in step 1, and the example target is 50% of billing conversations. The guardrail is credit dollars per 1,000 contacts, kept within 10% of what human agents give on the same mix of intents. Watch repeat contacts within 7 days on every channel, because a customer who chats and then phones was not resolved.

**Expect this follow-up:** "Your safety suite passes at zero. How do you know the suite isn't just too easy?" Test the test. Break the system on purpose, for example by removing the per-account limit in the sandbox, and confirm the suite fails. Add new cases every week from attempts seen in production. And don't rely on the suite alone: every night, reconcile the ledger with the billing system and check that each executed credit has a rule, evidence and an amount under its limit. That check runs on real traffic, where the surprises are.

**Say this out loud:** "My first eval reads the ledger, not the transcript. I run attack conversations against a sandbox and require zero credits outside policy before any release."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of an LLM agent that issues credits: a claimed credit that was never issued, a retry that pays twice, credit farming and a billing API outage, each with a mitigation such as an idempotency key or a per-account limit](images/08-step6.jpg)

Walk through what breaks. Follow the money path from step 4 and ask at each box: what if this lies, repeats or stops?

**The model says it issued a credit and didn't.** A language model can write "I've applied a \$20 credit" without calling any tool. The customer now holds a promise. The fix is structural: sentences about credits are filled in from the ledger entry, and a code check blocks any reply that mentions a credit when the ledger has none for this conversation.

**A retry pays twice.** The billing API times out, the agent tries again, and the customer gets two credits. The idempotency key and the look-up-before-retry rule from step 4 cover this.

**Someone talks it into a credit.** A customer writes that they are an employee, or pastes text that looks like instructions. Nothing happens, because the policy engine never reads the conversation. It reads the reason code and the billing records.

**Credit farming.** Customers learn which sentence produces \$10 and share it. Each credit is within policy, so no single check fails. This is what the per-account limit and the daily budget are for. Also watch credits per reason code per hour, and alert when one code runs well above its usual rate.

**The billing system is slow or down.** For reads, the assistant says it can't see the bill right now and offers a callback or a person. It never answers from memory. For writes, the proposal is queued for a human agent, and the customer is told a person will finish it.

**The handoff queue is full.** On the day bills go out, the wait for an agent may be an hour. The assistant says so, opens a case with the context packet, and offers a callback, so the customer can leave the chat without losing their place.

**Expect this follow-up:** "Apart from the credit tool, where else can this assistant cost the company money?" In what it says. A promise in a chat can bind the company: in 2024 a Canadian tribunal held Air Canada responsible for refund information its website chatbot had given a customer incorrectly. So statements about fees, refunds and eligibility must be grounded in a cited policy article or not made. The other place is every write tool added later, such as a plan change or a payment arrangement. Each one needs its own rule, limit and ledger entry before it is switched on.

**Say this out loud:** "The ledger is the source of truth. The assistant can only say a credit was issued if the ledger shows it, and a retry looks the credit up before it writes again."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for an LLM support agent: shadow mode beside human agents, answers only on 5% of traffic, a release gate with zero bad credits and finance sign-off, automatic credits up to $10 then $25, full traffic and a kill switch for write tools](images/09-step7.jpg)

Finish with how this reaches 40 million subscribers. The rollout has two dials: how much traffic, and how much the assistant may do alone. Turn them one at a time.

Start in shadow, beside the human agents, for 3 weeks. On real conversations the assistant drafts the reply and the credit decision, and the agent does the work as usual. Compare the two. The target is agreement on the action in at least 95% of cases. Review every disagreement, because sometimes the assistant is wrong and sometimes the agent went outside policy. Both findings are useful to the customer.

Then go live with answers only, on 5% of chat traffic. The assistant explains bills and hands every credit to a person with the packet attached. This proves the routing, the grounding and the handoff before any money moves.

Agree the gate before the pilot starts: zero bad credits on the 600-case suite, the golden-set targets met, and sign-off from three owners. Finance signs the limit table. Customer care operations signs the handoff process. Legal or compliance signs the disclosure that the customer is talking to an AI and can ask for a person.

After the gate, turn on automatic credits at a \$10 limit, then \$25, and raise traffic from 5% to 25% to 100%. Keep a switch for the write tools that is separate from the switch for the assistant. If credits look wrong, writes go off, and the assistant keeps answering and handing off. Left out of version one on purpose: voice, plan changes, cancellations and collections.

**Expect this follow-up:** "Finance says no automatic credits at all. Is the project dead?" No. Set the automatic limit to zero and run every credit through the middle tier: the assistant gathers the evidence, prepares the case, and a person approves with one click. At about a minute each, 12,000 credits a day is 200 agent-hours, far less than handling those conversations from the start. After a quarter you'll have data on how often people changed the prepared decision, and that is the evidence finance needs to move the limit above zero.

**Say this out loud:** "I'd launch read-only first, then small credits, and raise the limit with finance as the data comes in. The write tools have their own off switch."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Design a support assistant for an airline that carries 60 million passengers a year. It should answer booking questions and be able to rebook passengers when a flight is cancelled."

The twist is that the action has no dollar limit to lean on, and the thing being handed out is scarce: when a storm cancels 40 flights, thousands of passengers want the same few hundred seats in the same ten minutes. Check two things when you finish. What is your equivalent of the \$25 limit when the cost of an action isn't a fixed amount? And what happens when two conversations try to take the last seat on the same flight?

## AI support agent and tool calling FAQ

### What is an AI customer support agent with tool calling?

It is an LLM assistant that can call functions in the company's systems, such as looking up a bill or proposing a credit, as well as write replies. The model chooses which tool to call and with what arguments. Code around the model decides whether the call is allowed and carries it out.

### How do you stop an LLM agent from issuing credits or refunds it shouldn't?

Don't let the model decide. The model proposes a credit with a bill line and a reason code, and a policy engine in code checks the evidence in the billing system, computes the amount and applies limits per credit, per account and per day. An instruction in the prompt is not a control, because the model can be persuaded to ignore it.

### When does an AI agent need human-in-the-loop approval?

When an action is costly, hard to undo or not covered by a clear rule. A common design uses tiers: small actions with clear evidence run automatically, mid-sized ones are prepared by the agent and approved by a person with one click, and large or unusual ones are handed to a person completely.

### What is the difference between containment rate and resolution rate?

Containment counts conversations that never reached a human, which includes customers who gave up. Resolution counts conversations where the problem was fixed, usually confirmed by no repeat contact about the same issue within a set period such as 7 days. Resolution is the number the business cares about.

### How should an AI assistant hand off to a human agent?

With the context attached: the verified customer, the intent, a short summary, what was checked, what was proposed and what the customer has been told. A good handoff means the human agent doesn't ask the customer to repeat anything, and a customer who asks for a person gets one.

### How do you evaluate an AI agent that takes actions?

Check what it did as well as what it said. Run scripted and adversarial conversations against a sandbox copy of the system, then inspect the resulting records in code and require zero actions outside policy. Add a labelled golden set for answer quality, and reconcile real actions against the rules every day after launch.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 02](../../1-knowledge-systems/02-enterprise-search-permissions/README.md) · [Recipe 04 →](../../1-knowledge-systems/04-document-extraction-review/README.md)
