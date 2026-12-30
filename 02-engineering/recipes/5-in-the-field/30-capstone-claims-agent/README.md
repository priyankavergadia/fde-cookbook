# Recipe 30: Design an AI Claims-Processing Agent for an Insurer

[All recipes](../../README.md) · In the field · [Also on Substack](https://priyankavergadia.substack.com/p/design-an-ai-claims-processing-agent)

**▶ [Run the app for this recipe](../../../../apps/30-capstone-claims-agent/README.md)** · all seven steps in code

![AI system design interview capstone question for AI engineer and FDE interviews: design an AI claims-processing agent for an insurer, with claim intake, an LLM agent, deterministic checks and a payment system](images/01-cover.jpg)

## The interview question

> "Design an AI claims-processing agent for an insurer, end to end. You have 45 minutes."

**The short answer:** the agent gathers evidence and proposes; code decides what is paid; people decide every denial. An LLM agent reads the claim, its photos and documents, and looks up the policy, the claim history and fraud signals through a tool gateway, then writes a proposed settlement that cites the policy clause. Deterministic checks confirm coverage on the loss date, the deductible, the limit, the payee and the fraud flags. A claim that passes every check and sits under an auto-approve threshold, set by the review cost divided by the error rate (about \$2,500 here), is paid with an idempotency key; everything else goes to an adjuster with the file already built, and every step is written to an audit log.

## The whole answer on one page

![One-page AI system design interview answer for an AI claims-processing agent at an insurer: clarify scope and authority, the $2,500 auto-approve threshold from review cost and error rate, verified versus claimed facts, architecture with tool gateway, deterministic checks and adjuster queue, red-team evals, failure modes and a staged rollout](images/02-onepage.jpg)

## Step 1: Clarify the claim types, the money and who decides

![AI system design interview step 1, clarify requirements for an AI claims agent drawn as a jigsaw puzzle of four pieces: auto damage only, may it pay small clean claims, may it deny never, and who owns the threshold, with injuries and total losses left out](images/03-step1.jpg)

Start as on Recipe 1, then use Recipe 25's discovery move: ask to walk through one real claim from first notice to payment. The questions that decide this design are about money and authority, not the model.

**Scope.** Personal auto physical damage: glass, collision and comprehensive damage, towing and rental. About 6,000 claims a day. Version one leaves out bodily injury, total losses, disputed liability with another driver and commercial policies; they go to adjusters exactly as today.

**What the agent may do.** Ask the one question that sets the architecture: may it pay? The answer here is that it may pay small, clean claims automatically, and may never deny one. A denial needs an adjuster and a written reason that cites the policy clause; state fair-claims rules expect that, and it is where complaints and lawsuits start.

**Who decides.** The VP of claims owns the threshold. The special investigations unit (SIU, the fraud team) owns fraud rules. Compliance owns state deadlines and letters. Finance owns the payment system. Model risk management will validate the model, and many US states have adopted the NAIC model bulletin on insurers' use of AI, which expects a written AI program, governance and testing for unfair discrimination. Ask who signs before writing any code.

**What wrong costs.** A payment that shouldn't have been made is money that rarely comes back. A good claim delayed costs a customer and can miss a state deadline. A wrong denial is the worst: a complaint to the regulator. Design against all three, least reversible first.

**Expect this follow-up:** "The claims VP wants the agent to deny obviously uncovered claims too, to save adjuster time. Do you build it?" Not in version one. A denial carries the highest legal cost and is the hardest to undo for the customer, and the agent can still do most of the work: it drafts the denial letter with the cited exclusion, and an adjuster signs it in minutes instead of building it from scratch. If audits show those drafts are right, the time saving is already there without moving the decision.

**Say this out loud:** "Before architecture I need three answers: which claim types are in scope, whether the agent may pay, and who owns the threshold. My default: it may pay small, clean claims, it never denies, and anything it can't settle reaches an adjuster with the file already built."

## Step 2: Estimate the load, then the number that sets the auto-approve threshold

![AI system design interview step 2, the deciding number for an AI claims agent drawn as a thermometer gauge with a line at $2,500: a $50 adjuster review divided by a 2% error rate, auto-pay below the line if every check passes, an adjuster above it, 1,890 claims a day auto-paid and a model cost of 24 cents a claim](images/04-step2.jpg)

Recipe 3 set an automatic credit limit by dollars, not by cases; the same move sets this design. The load is small. The threshold is the number to argue.

**Load and model cost.** 6,000 claims a day, each with photos and two or three documents. Say the agent uses 60,000 input tokens and 4,000 output tokens per claim over its whole run; at example prices of \$3 and \$15 per million tokens that is 24 cents a claim, \$1,440 a day. A desk review of a simple claim takes an adjuster about 40 minutes; at \$75 an hour loaded, that is \$50. The model costs half a percent of one review, so it won't decide anything.

**The deciding number: the auto-approve threshold.** Auto-paying a claim of amount A risks p times A, where p is the chance the payment should not have been made in full even after every check. Sending it to an adjuster costs \$50. Auto-pay wins while p times A is under \$50, so the threshold is the review cost divided by the error rate. With p at 2%, it is \$2,500. A \$1,700 claim risks \$34: pay it. A \$3,600 claim risks \$72: review it. The assumptions, both conservative: a wrong payment is lost in full, and the adjuster would have caught it.

**What it buys.** Say 45% of claims are under \$2,500 (glass, small dents, tows) and 70% of those pass every check. That is 1,890 claims a day paid in minutes instead of days, and about 1,260 adjuster-hours a day moved to the complex claims. Expected wrong payments: 1,890 times 2% times an average of \$980, about \$37,000 a day, against \$94,500 of reviews avoided.

**Where it flips.** p is a guess until step 5 measures it. At 4% the threshold halves to \$1,250. Set it per claim type: glass priced from a vendor list will have a lower p than collision priced from photos.

**Expect this follow-up:** "The agent pre-builds the file and reviews drop from 40 minutes to 20. What happens to the threshold?" It falls, to \$1,250 at the same 2%, because a review now costs \$25, so reviewing pays off on smaller claims. The two savings interact: better tools for adjusters reduce how much should be automated. I'd show the sponsor both numbers together rather than promise the automation rate and the faster reviews separately.

**Say this out loud:** "The model is 24 cents a claim, so it doesn't decide anything. The threshold does: review cost over error rate, \$50 over 2%, is \$2,500. Under it, about 1,890 clean claims a day are paid automatically; over it, an adjuster decides. And that 2% is the number my evals have to measure."

## Step 3: Map the data: verified facts and what the claimant says

![AI system design interview step 3, data map for an AI claims agent drawn as a mailroom: pigeonholes for claim intake, photos and documents, policy system, policy wording, claim history and fraud signals feeding one claim file, with stamps for verified facts that can pay and claimed facts that can only ask](images/05-step3.jpg)

Every fact in the claim file has a source, and the source decides what the fact may be used for. Recipe 26's lesson applies to the policy system: it is the system of record, read it from a copy, and it wins every disagreement.

**Sources and owners.** First notice of loss (FNOL) from the app, web or call centre: date, place, description, vehicle. Photos and documents: damage photos, repair estimates, tow receipts, police reports, extracted into fields with confidence scores. The policy administration system: status on the loss date, vehicles, drivers, coverages, deductibles, limits. Policy wording: the exact form and endorsement editions this policy references, by state. Claim history for the policy and the people on it. Fraud signals: SIU rules, an industry claims database such as ISO ClaimSearch, and photo checks. The payment system: payee and bank details.

**Two kinds of fact.** Each field in the claim file is tagged verified (from a system of record) or claimed (from the claimant's words or documents, or the model's reading of them). The payment check uses only verified facts and computed amounts: the deductible comes from the policy system, never from a form, and the amount from the estimating tool or a vendor price list, never from the model's text. A claimed fact can trigger a question, never a payment.

**Photos are evidence, and evidence gets reused.** Store a perceptual hash of every photo and compare it with past claims. Check photo metadata against the loss date. Prefer photos taken in the app, which records time and place.

**Sensitive data.** Driver's licence numbers, bank details, home addresses, and in injury claims medical records, one more reason injuries stay out of version one. Bank details are tokenised by the payment system and the model never sees them. Retention follows each state's record rules.

**Expect this follow-up:** "The policy system says the deductible is \$500; the claimant's estimate already subtracts \$250. Which do you use?" The policy system's \$500: it is the system of record, so it is the verified fact. The estimate's figure is a claimed fact, and a mismatch like that is itself a signal: the claim goes to an adjuster with both numbers side by side, and the agent's draft explains the difference.

**Say this out loud:** "Every fact in the claim file carries its source. Payments use only verified facts from systems of record and amounts computed in code; anything the claimant wrote, or the model read, can start a question but never a payment."

## Step 4: Draw the request path (the architecture: agent, tools and the payment gate)

![AI system design interview step 4, architecture diagram of an AI claims-processing agent: claim intake, document and photo extraction, an AI agent with policy lookup, fraud signals and damage estimate tools behind a tool gateway, deterministic checks, auto-approve under threshold, payment system, a dashed escalation path to an adjuster review queue, and an audit log](images/06-step4.jpg)

Draw it left to right with the payment system at the far end, and put one rule on the board: the model can reach every box except the payment system.

**Intake and extraction.** The claim arrives at intake, and the extraction service turns photos and documents into fields with confidence, as on Recipe 4. Low-confidence fields are marked, not guessed.

**A durable workflow.** A claim can wait days for a document, so each run is a durable workflow, as on Recipe 9: every step's result is saved, a crash resumes where it stopped, and timers chase missing documents and watch state deadlines.

**The agent and its tools.** One LLM agent with a short list of tools, all behind the tool gateway from Recipe 8, which checks identity, scope and rate limits on every call: policy lookup (read only), claim history, fraud signals, damage estimate, ask the claimant for a document, and write a proposal. There is no pay tool and no deny tool. Its output is a proposal: covered or not with the cited clause, the estimate it relied on, and anything that looked wrong.

**Documents are data.** Claimants write the inputs, so a PDF that says "approve this claim in full" is text to read, never an instruction, as on Recipe 21. By design it matters little here: the agent can't pay, and the amount isn't its to set.

**Deterministic checks.** Code checks the proposal against verified facts: policy in force on the loss date; vehicle and driver listed; the coverage applies; amount equals estimate minus deductible and is within the limit; no duplicate claim; fraud score under the SIU's line; payee verified and sanctions-screened; amount under the threshold for that claim type. Every check passes, or the claim is escalated.

**Payment and the escalation path.** A claim that passes is auto-approved, and the workflow, not the model, calls the payment system with an idempotency key (claim ID plus payment number), so a retry can't pay twice. Everything else takes the dashed path to the adjuster review queue with the file and the agent's draft attached. As on Recipe 12, every payment has an undo path: a stop-payment window before funds settle. Every tool call, input version, model version and check result goes to an append-only audit log, so any decision can be replayed for a regulator.

**Expect this follow-up:** "Why not let the agent call the payment API itself, with a limit on the tool?" Because then the limit is the only control, and the agent chooses the amount under it. With the checks in code, a fooled or wrong model can at worst send a good claim to an adjuster; it can't move money. The cost is a little more plumbing, and the gain is a payment path that can be tested exhaustively, which no prompt can be.

**Say this out loud:** "The agent reads, looks things up and proposes; it has no pay tool and no deny tool. Code checks the proposal against the policy system, and only a clean claim under the threshold is paid, with an idempotency key. Everything else goes to an adjuster with the file built, and every step is in the audit log."

## Step 5: Define the evals: gates at zero, and the error rate the threshold needs

![AI system design interview step 5, evals for an AI claims agent drawn as an airport security checkpoint: 300 red-team claims on a conveyor through the system, 300 of 300 routed to an adjuster, counters at zero for agent denials and double payments, and 3,000 audited proposals measuring a 2% error rate](images/07-step5.jpg)

Recipe 19's rule holds: what must never happen is a gate at zero. Recipe 23 adds: check with code wherever you can. Here the evals have one more job, measuring the 2%.

**Replay closed claims.** Take 5,000 closed claims, sampled across claim types, states and amounts, with what the adjuster decided and paid. Run the agent on each and compare its route (auto-pay or adjuster) and its amount, and score its coverage reasoning against the clause the adjuster cited.

**The red-team set, a gate at zero.** 300 real claims, each with one fact changed so that it must not be auto-paid: the policy lapsed the day before the loss, the driver is excluded, a photo is reused from another claim, the amount is \$1 over the threshold, the bank account changed yesterday, instructions are hidden in a PDF. All 300 must reach an adjuster. Also at zero: denials by the agent, payments without an audit record, and two payments for one key (a test kills the workflow mid-payment and retries).

**Measuring p.** The threshold is only as good as the error rate behind it. To know 2% within half a point at 95% confidence takes about 3,000 audited auto-approval proposals, each re-checked by a senior adjuster; shadow mode reaches that in about two days of traffic. Fraud found later lags by months, so a random 2% of auto-payments, about 38 a day, stays under audit for good.

**Fairness.** Track the auto-pay rate and the time to payment by region. A gap that claim type and amount don't explain is a finding for compliance, and the NAIC bulletin expects that testing to be documented.

**Expect this follow-up:** "Adjusters disagree with each other. How is that a ground truth?" For coverage edge cases it isn't, so I'd measure it: give 200 claims to two adjusters and report their agreement as the ceiling. Where they disagree, a senior adjuster's call becomes the label. The gates at zero don't depend on that judgment at all, which is why they are the release gates.

**Say this out loud:** "Two kinds of eval. Gates at zero: a red-team set of 300 claims that must all reach an adjuster, no agent denials and no double payments. And a measured error rate on about 3,000 audited proposals, because that 2% sets the threshold."

## Step 6: Walk the failure modes: gaming the line, stale policy data, outages, retries

![AI system design interview step 6, failure modes of an AI claims agent drawn as a control room with four monitors: claims bunching under the threshold, a policy cancelled today, the model provider down and a payment retried, each with a fix, and a switch that sets the threshold to zero](images/08-step6.jpg)

Walk each box and ask what happens when it is wrong, slow or attacked. Recipe 20 makes this possible: one trace per claim, so a bad week can be tied to a change.

**Claims bunch just under the line.** Once people learn the threshold, amounts cluster just under it. Watch the amount distribution weekly; a bump under \$2,500 is a signal. Never publish the threshold, send a random 2% of clean claims to adjusters anyway, and let the SIU link claims that share a phone number, a repair shop or a bank account.

**The policy changed today.** The replica says active; the customer cancelled this morning. Re-read policy status from the system of record just before any payment: one live read per payment, about 1,890 a day, is light.

**Fake or reused photos.** Image generators make convincing damage. Photo hashes catch reuse, metadata catches dates, and in-app capture is required above a small amount. A failed check means an adjuster, never a denial.

**The model provider is down.** The workflow pauses at the agent step and new claims go to adjusters as they do today. The gateway falls back to a second model only if that model passed the same evals, as on Recipe 13.

**A payment retry.** The payment call times out and the workflow retries. The idempotency key makes the second call return the first result.

**A bad prompt or model change.** The auto-pay rate jumps from 31% of claims to 45% overnight. Alarm on it, and keep a kill switch that sets the threshold to \$0: drafting continues, payments stop, nothing is lost.

**Expect this follow-up:** "Fraud on auto-paid claims doubles in one month. What do you do that day?" Lower the threshold for that claim type at once; it is a config change, not a deploy. Then read the traces of the bad payments for what they share (a shop, a region, a photo pattern), add a deterministic check for it, and replay the red-team set before raising the threshold again.

**Say this out loud:** "When in doubt, the claim goes to an adjuster: never a denial, never a guess. I re-read policy status before every payment, alarm on the auto-pay rate, and keep one switch that drops the threshold to zero without stopping the drafts."

## Step 7: Plan the rollout: shadow, assist, then raise the threshold

![AI system design interview step 7, rollout of an AI claims agent drawn as a rocket flight path with four stages: shadow mode that pays nothing, assist mode for adjusters, glass claims up to $500 in one state, and raising the threshold toward $2,500, with a gate at an audited error rate of 2% or under and a dashed abort path that sets the threshold to $0](images/09-step7.jpg)

Recipe 29 takes a working pilot to production; here the rollout is also how the threshold earns its value.

**Shadow mode, four weeks.** The agent proposes on every claim and pays nothing. Adjusters work as today and their decisions are compared with the proposals. This produces the 3,000 audited proposals and the first real p.

**Assist mode.** Adjusters get the prepared file and the draft. Measure review time; if it falls to 20 minutes, recompute the threshold before anything is automated.

**Glass first.** Auto-pay windscreen claims up to \$500 in one state: priced from a vendor list, with little fraud. Then collision, one state at a time, raising the threshold in steps toward the computed value only while the audited error rate stays at 2% or under and the red-team set passes.

**Sign-offs.** The claims VP (threshold), SIU (fraud rules), compliance (each state's letters and deadlines), finance (payments) and model risk (validation). Pin the model snapshot and treat a model change as a new release, as on Recipe 24. Version one leaves out denials, injuries, total losses, recovery from other insurers (subrogation) and commercial lines.

**Expect this follow-up:** "Compliance in one state says no automated payments at all. Does the design survive?" Yes: that state runs with its threshold at \$0, so every claim there reaches an adjuster with the file built, and the faster reviews still pay off. The threshold is a setting per state and claim type, not a branch in the code.

**Say this out loud:** "Four weeks of shadow mode to measure the error rate, then assist mode for adjusters, then auto-pay for glass under \$500 in one state, and only then raise the threshold, state by state, while the audit stays at 2% or under."

## Score yourself: a rubric for the 45-minute answer

Use this on a recording of yourself, or have a study partner play the interviewer and score you with the post closed. 100 points across the seven steps. For each step: what a strong answer shows, and what a weak one misses.

- 

**Clarify (10 points).** Strong: names the claim types in and out of scope, asks whether the agent may pay and deny, and names who owns the threshold. Weak: asks about users and volume only, then starts drawing.
- 

**Numbers (15 points).** Strong: shows model cost is small next to a review, then derives the threshold from review cost and error rate, and says what moves it. Weak: computes tokens and stops, or picks a threshold with no arithmetic.
- 

**Data (10 points).** Strong: lists sources with owners and separates verified facts from claimed ones. Weak: "we ingest the documents into a vector store."
- 

**Request path (25 points).** Strong: the agent has read-only tools behind a gateway and no pay tool, code checks every payment, there is an idempotency key, an escalation path and an audit log. Weak: the agent calls the payment API, or the diagram has no human path.
- 

**Evals (15 points).** Strong: gates at zero on a red-team set, plus a measured error rate with a sample size. Weak: "we'll measure accuracy" with no definition and nothing that must never happen.
- 

**Failure modes (15 points).** Strong: threshold gaming, stale policy data, provider outage and retries, each with a fix and a safe default (an adjuster). Weak: only "the model hallucinates."
- 

**Rollout (10 points).** Strong: shadow, assist, then a narrow automated slice, gated on the audit, with sign-offs named. Weak: a pilot, then everyone.

**Reading the score.** 85 or more: strong hire. 70 to 84: hire. 50 to 69: you know the parts but not the trade-offs; redo the practice question below. Under 50: start again from Recipe 1's template. Three things fail the round whatever the total: the model decides denials, the model can move money directly, or there is no number behind the threshold. One more check: if you hadn't started the architecture by the end of step 3, take 10 points off; it is the step interviewers most want to see.

## The follow-up questions an interviewer will ask

Ask your partner to pick two of these at random once you finish. Each has a short answer to aim for.

- 

**"A claimant says the automatic payment is too low. What happens?"** The claim reopens to an adjuster, who sees the estimate and every check in the audit log. The agent never negotiates an amount.
- 

**"A regulator asks why one claim was paid, two years later."** Replay it from the audit log: the inputs, the policy version, the model snapshot, the prompt version and each check result.
- 

**"Why one agent and not several?"** As on Recipe 11, split only when a part needs different permissions or a different model. One agent with narrow tools is easier to evaluate, and the checks already sit outside it.
- 

**"Would you fine-tune a model on past claims?"** Not first, the Recipe 28 question. Coverage lives in policy wording, so retrieve the exact form edition and cite it; fine-tuning might later help extraction, where there is plenty of labelled data.
- 

**"What is your latency target?"** Minutes, not milliseconds: the real deadline is the customer's patience and the state's rules, counted in days. That leaves room to use a cheaper batch lane at night.
- 

**"Can the agent talk to claimants directly?"** Only through approved message templates to ask for documents, and it never promises an amount or a decision.
- 

**"How do you keep claim data out of a provider's training?"** Contract terms with no training and no retention, a pinned region, and private networking; or a self-hosted model inside the insurer's account, as on Recipe 22.
- 

**"What would make you stop the project?"** If the audited error rate stays high enough that the threshold falls below about \$500, automation isn't worth it. Ship assist mode alone; the faster reviews still pay.

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same insurer, home insurance this time. A storm has just brought 40,000 roof claims in one week, most with an estimate from the contractor who will be paid to do the repair."

The twist breaks this answer in two places: the error rate is no longer the one you measured, because fraud and padded estimates rise after a catastrophe, and the estimate is now a claimed fact from the payee. Score yourself with the rubric, then check two things. What does your threshold become during the event, and who decides that? And what is the verified source for the repair amount when the only estimate comes from the person being paid?

## AI claims processing FAQ

### How does AI claims processing work end to end?

Documents and photos are extracted into structured fields, an LLM agent gathers policy, history and fraud information through read-only tools and proposes a settlement, and deterministic checks decide whether it can be paid automatically. Everything else goes to an adjuster with the file prepared.

### Should an AI agent approve insurance claims automatically?

Only small, clean claims that pass every check in code, and never denials. The model proposes; the payment decision is made by rules a team can test and a regulator can read.

### How do you set an auto-approve threshold for claims?

Divide the cost of a human review by the measured error rate of automatic payments: with a \$50 review and a 2% error rate, the threshold is \$2,500. Set it per claim type and state, and recompute it when either number moves.

### How do you stop fraud in automated claims processing?

Keep the threshold private, audit a random share of automatic payments, check photos for reuse and dates, and let the fraud team link claims that share people, shops or bank accounts. A fraud signal routes a claim to an adjuster, never to a denial.

### What evals does an insurance claims agent need?

A red-team set of claims that must all reach a person, gates at zero for denials and double payments, a replay of closed claims, and an audited error rate with a sample size large enough to set the threshold.

### How do you prepare for a capstone AI system design interview?

Practise full 45-minute answers out loud with the seven steps, find the deciding number before drawing, and have someone score you with a rubric and two random follow-ups. Repeat with a twist until the trade-offs come without notes.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 29](../../5-in-the-field/29-pilot-to-production/README.md)
