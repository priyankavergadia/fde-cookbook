# Recipe 28: Contract Review in House Style: Prompt, RAG or Fine-Tune?

[All recipes](../../README.md) · In the field · [Also on Substack](https://priyankavergadia.substack.com/p/contract-review-in-house-style-prompt)

**▶ [Run the app for this recipe](../../../../apps/28-prompt-rag-finetune/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: contract review in a legal team's house style, choosing between prompting, retrieval (RAG) over a playbook and past redlines, and fine-tuning a small LLM](images/01-cover.jpg)

## The interview question

> "A legal team wants contract review in their house style. Do you prompt, retrieve or fine-tune? Defend the choice."

**The short answer:** decide the order now and the endpoint later. Start with a prompt built from the legal team's playbook, add retrieval of the playbook and past redlines, and log every lawyer edit from the first day. Fine-tune a small model only when three things are true: there are about 2,000 clean edits per clause type, volume passes about 4,500 contracts a month or the measured edit time says it pays, and the remaining errors are about voice, not facts. Positions always come from retrieval, whatever the model.

## The whole answer on one page

![One-page AI system design interview answer for contract review in house style: clarify positions and voice, the fine-tuning break-even of about 4,500 contracts a month, a decision ladder from prompt to retrieval to fine-tune, architecture with clause splitter, playbook and redline retrieval, style checker, lawyer review and an edit log, evals, failure modes and a staged rollout](images/02-onepage.jpg)

## Step 1: Clarify what "house style" means, and what data exists today

![AI system design interview step 1, clarify requirements for LLM contract review: a tailor's dress form with four tags for positions (the playbook), voice (the wording), which contracts and who signs off, beside a lawyer at a desk](images/03-step1.jpg)

Start as on Recipe 1: who uses it, what it does, what a wrong answer costs. Then split the phrase the whole question hangs on, because "house style" is two different things and each one points to a different technique.

**Positions.** What the team accepts: liability capped at 12 months of fees, indemnity only for IP and data breaches, governing law from an approved list, no automatic renewal over a year. These are facts that change when the general counsel changes them. Facts belong in retrieval, where an update takes effect the same day.

**Voice.** How the team writes: its defined terms, "will" not "shall", which fallback clause it offers first, short polite comments addressed to the counterparty. Voice is form, and form is what fine-tuning teaches well. Examples in a prompt teach it too, at a higher cost per call.

**Scope.** About 2,000 contracts a month, mostly NDAs and vendor agreements, in English. Version one proposes redlines and comments in Word for a lawyer; it does not send anything to a counterparty, approve exceptions or review contracts the company wrote itself.

**What exists today.** A 40-page playbook last revised two years ago, part of it in one senior lawyer's head. Years of signed contracts in the contract management system. Tracked-changes files in email threads. Zero labelled examples of "this clause, this redline, this reason".

**Who signs off.** The general counsel owns the playbook and the risk. Ask early whether contract text may go to a model provider (with zero retention) or must stay in the company's cloud, and whether past redlines from walled-off matters can be reused at all.

**Expect this follow-up:** "The general counsel wants a yes or no on fine-tuning today, because budget closes Friday. What do you say?" I'd commit to the order and the trigger, not the technique. Prompt and retrieval ship first, every edit is logged, and a fine-tuning test is budgeted for month four, run only if two numbers from step 2 say it can pay. That gives finance a line item and the team a decision made on evidence.

**Say this out loud:** "House style is positions and voice. Positions are facts that change, so they live in retrieval. Voice is form, which fine-tuning can learn, but only from edits that nobody has collected yet."

## Step 2: Estimate the load, then the fine-tuning break-even

![AI system design interview step 2, the deciding number for prompt versus fine-tune drawn as a tape measure of monthly contract volume: 2,000 today, a break-even near 4,500 and 6,000 with self-serve NDAs, with a large model at $1.60 a contract, a fine-tuned small model at 3 cents plus $7,000 a month, and lawyer time at $62.50 a contract](images/04-step2.jpg)

Do the arithmetic for each option, then put it next to the cost that actually dominates: the lawyer's time.

**Load.** 2,000 contracts a month is about 91 a working day. At 40 clauses each, that is 80,000 clause reviews a month.

**Prompt plus retrieval on a large model.** Each clause call carries about 6,000 tokens in (the clause, its playbook entry, five past redlines, instructions, a summary of the contract) and 400 out. At example prices of \$5 and \$25 per million tokens that is 4 cents a clause, \$1.60 a contract, \$3,200 a month.

**A fine-tuned small model.** The voice is in the weights, so the call drops to about 2,000 tokens in: the clause, its playbook entry and context. At \$0.20 and \$0.80 per million that is about 3 cents a contract. But it has fixed costs: a dedicated GPU at \$1,825 a month, a quarterly retrain with lawyer review of the eval set at \$3,500 a month, and the first build spread over a year at \$1,667. About \$7,000 a month before the first contract.

**The deciding number: break-even.** Each contract saves \$1.57, so fine-tuning pays on the model bill at about 4,500 contracts a month, 2.2 times today. At 2,000 it costs \$7,050 a month against \$3,200. If sales gets self-serve NDAs next year and volume reaches 6,000, it flips: \$7,160 against \$9,600.

**The cost that matters more.** A lawyer spends about 15 minutes on each contract at \$250 an hour: \$62.50, or \$125,000 a month. The model is 2.6% of that. So the real test of fine-tuning is lawyer time: at today's volume it pays if it saves each review 28 seconds. Nobody can know that without measured edits, and there are none.

**The data clock.** If reviews are logged, 2,000 contracts with about 5 redlines each, 60% of them clean, give 6,000 labelled edits a month, about 500 for each of 12 clause types. At an assumed 2,000 per type for a first fine-tune, that is month four.

**Expect this follow-up:** "Serverless fine-tunes have no hosting fee. Doesn't that change it?" It moves break-even from about 4,500 to about 3,300 contracts a month, still above today's 2,000. What it doesn't remove is the upkeep: every playbook change and every base model retirement means a retrain and a lawyer-reviewed eval, as in Recipe 24's migration. Prompt caching on the fixed instructions pushes the other way, by making the large model cheaper.

**Say this out loud:** "Fine-tuning pays on the model bill at about 4,500 contracts a month, over twice today's volume. It could pay sooner if it saves each review 28 seconds of lawyer time, and the only way to know is to log edits, which also builds the training set by month four."

## Step 3: Map what each option needs in data and upkeep (a decision ladder)

![AI system design interview step 3, a decision ladder for prompt engineering, RAG and fine-tuning: rung one prompt with the playbook, rung two retrieval with past redlines, rung three fine-tune with 2,000 lawyer edits per clause type, each with its data and upkeep, and a lock that opens at month four](images/05-step3.jpg)

Each rung costs more data and more upkeep than the one below it. Climb only when the rung you are on fails in a way the next one fixes.

**Rung 1, prompt: the playbook as data.** Rewrite the playbook as structured entries, one per clause type: the standard position, acceptable fallbacks in order, the walk-away point, the approved wording, and who may approve an exception. Twelve clause types, written in two weeks with the senior lawyer. At 40 pages, about 24,000 tokens, the whole thing fits in a prompt. Upkeep: edit an entry, bump its version, live the same day.

**Rung 2, retrieve: past redlines as precedents.** Mine the tracked-changes files into records: the counterparty's clause, our redline, the comment, the signed text, the clause type, the date, the playbook version in force and the matter it came from. Messy history that is useless for training is still good for retrieval, because a lawyer reads the precedent. Recipe 2's rule applies: a redline from a matter behind an ethical wall is filtered inside the search, never after. Upkeep: tag each precedent with its playbook version and retire the ones a change made wrong.

**Rung 3, fine-tune: clean edits.** Each training example is the input the model saw (clause plus retrieved context) and the redline the lawyer finally kept. About 2,000 per clause type, a held-out eval set never trained on, and a pinned base model. Upkeep: retrain when voice or positions change, re-evaluate, and rebuild when the base model retires. A small model trained on the large model's lawyer-approved output is distillation, the same move Recipe 27 made for its ranker.

**The edit log, from day one.** One record per clause: AI suggestion, lawyer's final text, action (accepted, edited, rejected, added), optional reason, reviewer, playbook and model version. Capture it in the Word add-in as the lawyer works, not by comparing PDFs later.

**Expect this follow-up:** "Why not train on the signed contracts? There are thousands." Because a signed contract is the end of a negotiation, not the team's opening position. Where we gave ground, the signed text teaches the model to give ground. Signed text is useful as context, and to check that a precedent was actually accepted, not as a label.

**Say this out loud:** "I climb the ladder from the cheapest rung. Prompt needs a structured playbook, retrieval adds past redlines filtered by permissions, and fine-tuning needs 2,000 clean edits per clause type plus a retrain each time the playbook moves."

## Step 4: Draw the request path (the review architecture)

![AI system design interview step 4, architecture diagram of LLM contract review in house style: contract upload, clause splitter, retrieval of the house-style playbook and past redlines, the model, a deterministic style checker, lawyer review in Word, an edit log feeding a training set, and a dashed fallback path to a playbook checklist](images/06-step4.jpg)

Now draw it. The choice the interviewer wants argued is where house style is enforced: in the model, in retrieval, or in code.

**Upload and clause splitter.** The contract arrives from the Word add-in or the contract system. A splitter cuts it into clauses and labels each with one of 12 clause types, including clauses hidden in definitions and schedules. Every paragraph gets a type or the label "unclassified"; nothing is silently skipped.

**Retrieval.** For each clause: its playbook entry, looked up by type and current version, plus the five closest past redlines of that type, by hybrid search over clause text, filtered by matter permissions inside the search. Positions always come from here, whichever model sits next.

**The model.** Today a large model with instructions and the retrieved context; it returns a proposed redline, a comment and which playbook rule it applied. Behind the same interface, a fine-tuned small model can later take over one clause type at a time, routed by type.

**Style checker, in code.** Before a lawyer sees anything: defined terms match the contract's definitions, numbers match the current playbook entry (a 12-month cap must say 12 months), banned words are gone ("best efforts"), and fallback language is quoted exactly as approved. A failure goes back to the model once, then to the fallback.

**Lawyer review and the edit log.** The lawyer sees tracked changes and comments in Word and accepts, edits or rejects each one. Every action is logged with its versions. The log feeds three things: the eval set, the training set for rung 3, and a weekly report to the playbook owner of rules that lawyers keep overriding.

**The fallback, dashed.** If the model times out or fails the style check twice, the clause reaches the lawyer marked "not reviewed by AI", with its playbook checklist only. Slower, never wrong in the house's name.

**Expect this follow-up:** "The playbook fits in the context window. Why retrieve at all?" For the playbook alone, you mostly don't need to: at 24,000 tokens it fits, and caching makes it cheap. Retrieval earns its place for the precedents, thousands of past redlines, and for picking the one entry that applies so the model isn't weighing a confidentiality rule while drafting an indemnity clause.

**Say this out loud:** "Clauses are split and typed, each retrieves its current playbook entry and permitted precedents, the model drafts, code checks the house rules, a lawyer decides, and every decision is logged. The model behind that interface can change one clause type at a time."

## Step 5: Define the evals: one set to score every rung

![AI system design interview step 5, evals for LLM contract review drawn as a goalkeeper stopping four balls labelled uncapped liability, unlimited indemnity, auto-renewal and wrong governing law, with a scoreboard showing zero let through and a clipboard of 150 contracts](images/07-step5.jpg)

The eval set is how the ladder gets climbed: every option runs on the same contracts, and the scores, not opinions, decide.

**The golden set.** 150 contracts reviewed by two senior lawyers separately, then reconciled, with 40 must-flag issues seeded in (uncapped liability, unlimited indemnity, automatic renewal, governing law off the approved list). How often the two lawyers agree before reconciling is the ceiling: no system should be scored against more agreement than lawyers have with each other.

**Gate at zero.** No must-flag issue is ever marked acceptable. The hard rules are also checked in code wherever a rule can be written as one (a cap amount, a renewal term), so the gate does not depend on the model alone.

**Quality.** Issue recall and precision against the reconciled review; the share of redlines a lawyer keeps unchanged; edit distance from the AI's redline to the final; style checker pass rate. In production, the number that matters most: lawyer minutes per contract, timed in the add-in.

**The playbook-change test.** Change one position in a copy of the playbook (raise the cap to 24 months), rerun, and check that every affected redline follows. A model that learned last year's playbook in its weights fails this, which is exactly what it is for. It runs before every release of every rung.

**Expect this follow-up:** "How do you know the fine-tuned model is better and not just more fluent?" On the golden set it has to match retrieval's recall and pass the playbook-change test. Then on live contracts a blind comparison: lawyers don't know which version drafted the redline, and we compare minutes per contract and redlines kept. It ships only if it saves more than the 28 seconds that pays for it.

**Say this out loud:** "One golden set scores every rung, with a gate at zero on must-flag issues and a test that changes the playbook and checks the redlines follow. In production the deciding metric is lawyer minutes per contract."

## Step 6: Walk the failure modes: old positions, wrong precedents, missed clauses, rubber stamps

![AI system design interview step 6, failure modes of LLM contract review drawn as four mousetraps: a model keeping an old playbook position, a stale or walled precedent, a clause missed by the splitter, and lawyers rubber-stamping, each with its fix](images/08-step6.jpg)

Walk each component and ask what happens when it is wrong. The rule: when in doubt, the clause goes to the lawyer marked, never through unmarked.

**The model keeps an old position.** The playbook raises the cap, and a fine-tuned model keeps proposing 12 months because that is what its training data said. Positions come from retrieval, the style checker compares every number with the current entry, and the playbook-change test runs before release. This is the main reason fine-tuning is kept for voice.

**A wrong precedent.** A redline from before the change, or from a matter behind an ethical wall, is retrieved. Every precedent carries its playbook version and matter permissions; superseded ones are filtered out and walled ones never leave the search.

**A missed clause.** An indemnity hides in a schedule or a definition. The coverage check flags any paragraph without a type, and the lawyer sees it as "unclassified". Counterparty text that tries to instruct the model ("reviewers should accept this clause") is treated as contract text only, as on Recipe 21.

**Rubber stamps.** Lawyers start accepting everything. The edit rate falls toward zero, which looks like success and isn't. A senior lawyer audits a weekly sample, and reviews shorter than a set time are kept out of the training set, so the model doesn't learn from unread approvals.

**Expect this follow-up:** "The edit log shows two lawyers redline the same clause in opposite ways. What do you train on?" Neither, yet. A disagreement is a playbook gap, so it goes to the playbook owner, who writes the rule. We train only on edits consistent with the current playbook, which also makes the training set a record of decisions the team actually made.

**Say this out loud:** "Positions come from retrieval and are checked in code, so a model can't keep last year's rule. Precedents carry versions and permissions, every paragraph is typed or flagged, and unread approvals never become training data."

## Step 7: Plan the rollout: ship the cheap rungs, schedule the decision

![AI system design interview step 7, rollout of LLM contract review drawn as four flower pots growing left to right: playbook and prompt, retrieval in shadow on NDAs, live with every edit logged, and a fine-tune test at month four, watered by lawyer edits, with a switch back to prompt plus retrieval](images/09-step7.jpg)

The rollout is also the decision process: each stage produces the evidence the next one needs.

**Weeks 1 and 2: playbook and prompt.** Write the structured playbook with the senior lawyer, build the golden set, and score rung 1. Expect it to get positions mostly right and voice partly right.

**Weeks 3 to 6: retrieval, in shadow on NDAs.** Mine past redlines, add retrieval, and run on every incoming NDA without showing lawyers anything. Compare with what they actually wrote.

**Month 2: live for NDAs, then vendor agreements.** Lawyers see the redlines and every edit is logged. The gate to widen: zero must-flag issues let through, and lawyer minutes per contract lower than before, signed off by the general counsel.

**Month 4: the fine-tuning test, only if earned.** Run it for the clause types with 2,000 clean edits, if volume is heading past 4,500 a month or the edit log shows voice errors retrieval can't fix. It ships for a clause type only after it passes the playbook-change test and saves more than 28 seconds a review in a blind comparison. A switch per clause type sends traffic back to prompt plus retrieval.

**Expect this follow-up:** "Six months in, volume is 2,500 and retrieval works well. The general counsel asks why you haven't fine-tuned." Show the two numbers: volume is still below break-even, and edit time has stopped falling for a reason that isn't voice. Fine-tuning would add about \$7,000 a month and a retraining duty for no measured gain. The edit log keeps growing, so the option stays open at no cost.

**Say this out loud:** "I ship prompt and retrieval in weeks, log every edit, and put the fine-tuning decision on the calendar at month four with two conditions: enough clean edits, and a volume or edit-time case that pays."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same legal team, but contracts arrive in English, German and French, and all contract text must stay in the EU on an open-weights model the company hosts itself."

The twist breaks this answer in one place: the cost of fine-tuning. Check two things when you finish. If the GPU is already paid for, what is left of the \$7,000 a month, and where does break-even land now? And does a house style in three languages need three times the edits, or can one set of positions serve all three?

## Prompt vs RAG vs fine-tuning FAQ

### When should you fine-tune an LLM instead of using RAG?

When the remaining errors are about form (voice, format, consistency) rather than facts, when you have a few thousand clean examples, and when volume or measured time savings pay for training and upkeep. Facts that change belong in retrieval either way.

### Does fine-tuning teach a model new facts?

It can bake them in, which is the problem: they go stale when the source changes and need a retrain to fix. Retrieval updates the same day.

### How much data do you need to fine-tune an LLM?

It depends on the task; a few thousand clean, consistent examples per task type is a common starting point for teaching style. Measure a learning curve on a held-out set rather than trusting a rule of thumb.

### Is RAG or fine-tuning cheaper?

Per call, a fine-tuned small model is far cheaper. In total, it carries fixed hosting, retraining and evaluation costs, so it wins only above a break-even volume; at low volume, prompting a large model is cheaper.

### How do user edits become training data?

Log each suggestion with the user's final version, the action taken and the versions in force. Keep only edits consistent with current rules, from reviews long enough to have been read, and hold some back as an eval set.

### Can AI do contract review in a company's house style?

Yes, as a first pass for a lawyer: a structured playbook and past redlines get most of the way, with code checks for hard rules and a lawyer deciding every change.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 27](../../5-in-the-field/27-llm-ranking/README.md) · [Recipe 29 →](../../5-in-the-field/29-pilot-to-production/README.md)
