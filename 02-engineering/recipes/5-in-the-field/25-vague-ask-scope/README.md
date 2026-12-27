# Recipe 25: “We Want AI”: Scope a Bank’s Fraud Project in One Hour

[All recipes](../../README.md) · In the field · [Also on Substack](https://priyankavergadia.substack.com/p/we-want-ai-scope-a-banks-fraud-project)

**▶ [Run the app for this recipe](../../../../apps/25-vague-ask-scope/README.md)** · all seven steps in code

![AI system design interview and FDE interview question: a bank's head of fraud operations says we want AI; scope a first LLM use case for fraud alert triage in a one-hour discovery meeting](images/01-cover.jpg)

## The interview question

> "A bank's head of fraud operations says: 'We want AI.' You have one hour with them. What do you ask, and what do you propose?"

**The short answer:** spend the hour on their work, not on AI. Ask why now, ask them to walk you through one alert from open to close, find where the analyst hours go, and find who can say no. Then propose one workflow where a person still decides: an LLM gathers the case data and writes a one-screen triage summary for each fraud alert, and the analyst makes every call. Agree the success number before building (median time on false-positive alerts from 12 minutes to 8, with missed fraud not rising), write down what you won't do, and leave with a 90-day plan and three things you need from them.

## The whole answer on one page

![One-page FDE interview answer for scoping an AI project with a bank's fraud operations team: discovery questions, analyst hours on false-positive alerts, data owners, an LLM triage summary architecture with analyst review, evals, failure modes and a 90-day rollout plan](images/02-onepage.jpg)

## Step 1: Clarify in the room: the discovery questions

![FDE interview step 1, a discovery meeting with a bank's head of fraud operations who says we want AI, with four sticky-note discovery questions on the wall: why now, show me one alert, where do the hours go, who can say no](images/03-step1.jpg)

"We want AI" is a feeling, not a requirement. Your job in the hour is to find the requirement under it. Plan the hour: about 10 minutes on goals and why now, 25 on walking through the work, 10 on data and constraints, 15 on a proposal and the next step.

**Why now?** Something changed: a backlog, a new scam wave, a regulator's finding, a board goal, a competitor's press release. The trigger tells you what success looks like to them. Say the answer is that alert volume grew 20% this year and headcount didn't, and there is a two-day backlog.

**Show me one alert.** The most useful request in the hour: "Can you open an alert from this morning and show me what your analyst did?" You'll watch someone open the case tool, then the card transaction history, the customer profile, the login and device history, and past cases, copy facts into a note, decide, and close. Count the screens and the minutes.

**Where do the hours go?** How many analysts, how many alerts a month, what share turn out to be false positives, how long each kind takes. Most fraud teams know their alert volume and false-positive rate. Fewer know minutes per alert, but their case tool has open and close timestamps.

**What have you tried, and who can say no?** Earlier projects tell you where the bodies are. Then the approvers: model risk management, compliance, information security, the data owners for each system, and often the analysts' managers. Ask each what they would refuse. Ask the head of fraud ops what they themselves would not accept, for example anything that contacts customers.

Write their words down. In step 7 the proposal quotes them back.

**Expect this follow-up:** "The head of fraud ops says: 'Just tell me what AI can do for us.' What do you do?" Give two short examples from similar teams, then turn back to their work: "Before I pitch anything, can you walk me through one alert from this morning?" A menu of ideas gets polite nods. A proposal built on their own minutes and screens gets a sponsor. If they won't show the work, that is a finding too: the project has no access yet.

**Say this out loud:** "I'll spend most of the hour on their work, not on AI: why now, one real alert from open to close, where the hours go, and who can say no. The proposal comes from those answers."

## Step 2: Find the number that picks the first use case

![FDE interview step 2, the deciding number for a fraud operations AI project: 72,000 alerts a month, 68,400 false positives at 12 minutes each (8 gathering, 4 deciding), 13,680 analyst hours a month, and a triage summary that saves 4,560 hours](images/04-step2.jpg)

Here you do the arithmetic on a napkin in front of them, with their numbers. The number that decides the first use case is analyst hours a month spent on alerts that turn out fine.

**Their capacity.** Say 120 analysts, 22 working days, 6.5 hours a day on cases: 17,160 hours a month.

**Where it goes.** 72,000 alerts a month, about 3,273 a working day. 95% turn out to be false positives: 68,400. A false positive takes 12 minutes, 8 of them gathering facts from five screens and 4 deciding. A real fraud case takes 50 minutes: calling the customer, blocking the card, writing it up. So false positives take 13,680 hours, real fraud 3,000, together 97% of capacity. **82% of the team's case time goes to alerts that turn out fine.** That is the deciding number, and it explains the backlog: with 20% more alerts there is no slack.

**Rank the candidates by hours touched, then by who decides.** Five ideas come out of a meeting like this:

- A triage summary that gathers the facts for every alert. Cut 12 minutes to 8 and it saves 4,560 hours a month, about 32 analysts' worth. A person still decides.
- Auto-closing obvious false positives. Bigger saving, but the AI now decides about a customer's account.
- Drafting the write-up for confirmed fraud. Saving 10 of the 50 minutes is 600 hours: real, but 7.6 times smaller.
- A new scoring model that raises fewer false alerts. The biggest prize, and the bank's most validated model.
- A customer-facing chatbot for fraud claims. Not fraud operations' system, and it talks to customers.

The summary is small (one workflow, read-only, a person decides) and still matters (it touches 82% of the hours). Cost won't decide it: at about 2.4 cents a summary with example prices, all 72,000 alerts cost about \$1,728 a month, against \$273,600 of analyst time saved at an example \$60 an hour.

**The success number, agreed now:** median handling time on alerts closed as false positive, from 12 minutes to 8, with missed fraud not rising. Write it on the whiteboard and get a nod before you design anything.

**Expect this follow-up:** "Auto-closing saves the whole 12 minutes. Why not propose that?" Because then the AI decides about a customer's account, so it needs model validation, a fair-treatment review and an answer for every real fraud it closes. That won't fit in 90 days. The summary pilot builds what auto-closing needs: three months of analyst decisions next to the facts the model saw, which is the eval set for a later, narrow auto-close of the lowest-risk band.

**Say this out loud:** "82% of the team's case hours go to alerts that turn out fine. A summary that cuts 12 minutes to 8 saves about 4,560 hours a month and keeps the analyst deciding, so it can ship in 90 days."

## Step 3: Map the data: what exists, who owns it, what's labelled

![FDE interview step 3, data owners for a fraud alert triage project: the alert queue and past cases owned by fraud operations, card transactions owned by payments IT, the customer profile owned by retail banking, login and device data owned by security, with read-only access requested in week 1](images/05-step3.jpg)

On most days this step maps sources into an index. Today it answers three questions per system: does the data exist, who owns it, and how long will access take?

**Five systems, the ones the analyst opened in step 1.** The alert queue and case tool (fraud operations owns it). Card and payment transactions (payments IT). The customer profile and contact history (retail banking). Login and device history (the security team). Past cases and their outcomes (fraud operations again). The first workflow uses nothing the analyst can't already see, which is what makes the access requests easy to approve.

**Owners and timelines.** Each owner gets a written request in week 1: which fields, read-only, for which purpose, retained how long, inside the bank's own cloud or data center. Access is usually the longest task in a bank project, longer than the build. Ask which systems already feed the bank's analytics platform: a governed copy there can be approved faster than a new connection to production.

**Labels you get for free.** Every past alert has a disposition: a year is about 864,000 labelled alerts. But dispositions are analyst opinions. Chargebacks and customer fraud reports within 60 days are the outcome, and they override the disposition when they disagree.

**Sensitive by default.** This is customer financial data. Prompts, summaries and logs stay inside the bank's boundary, logs hold alert IDs and not text, and the summary shows only fields the analyst is already allowed to see.

**Expect this follow-up:** "Analysts make mistakes. How do you build an eval set you trust?" Use outcomes, not opinions: an alert closed as a false positive that turns into a chargeback within 60 days is relabelled as fraud. Then have two senior analysts double-review a few hundred alerts, so you know how often analysts disagree with each other. That disagreement rate is the ceiling: you can't ask a summary to be more right than the people grading it.

**Say this out loud:** "Five systems, five owners, read-only requests in week 1, because access is the long pole. The analyst's past decisions, corrected by 60-day chargebacks, are the eval set."

## Step 4: Draw the request path (the first workflow's architecture)

![FDE interview step 4, architecture diagram of an LLM fraud alert triage workflow inside the bank: alert queue, case data fetcher with read-only connectors to transactions, customer, devices and past cases, LLM triage summary with fact checks, analyst review in the case tool, decision log, and a dashed fallback to today's screens](images/06-step4.jpg)

Now draw the proposed first workflow. It is deliberately small. The decision the interviewer wants argued is what the model is allowed to say.

**Alert queue.** The scoring engine raises alerts as today. Nothing upstream changes: no new rules, no change to the scoring model.

**Case data fetcher.** On each new alert, a service pulls the same facts the analyst gathers by hand: the triggering transaction and the reason codes that fired, 90 days of transactions, the customer's profile and recent contacts, recent logins and devices, and past cases. Read-only connectors, one per system, with the bank's service accounts. This is plain code, no model.

**LLM triage summary.** The model gets those facts as structured data and writes one screen: why the alert fired, what is unusual against this customer's normal pattern, what is normal, and open questions. Every fact carries a link to its source record. Checks in code run on every summary: each amount, date, merchant, country and device must match a fetched field, or the summary is withheld. The model runs inside the bank's boundary, through whatever model service their approvals allow.

**What it doesn't say.** No "likely false positive", no score, no recommended action. A recommendation would anchor the analyst, and it would make this a decision model in model risk's eyes. The summary describes, the analyst decides.

**Analyst review.** The summary appears inside the case tool, on the alert, not in a new tab. The analyst checks links where needed, decides and closes as today, plus a "summary was wrong" button.

**Decision log.** For every alert: summary version, model and prompt version, what the analyst opened, the decision, time to close. This is the measurement for the success number and the future eval set.

**Fallback.** If a fetch fails, a check fails or the model is slow, the alert goes to the analyst exactly as today: the dashed line. The worst case is today.

**Expect this follow-up:** "Why not show a 'likely false positive' score next to the summary? It would save more time." It might, but analysts would start closing on the score, and an uncalibrated score is a classifier that model risk would need to validate before analysts rely on it. I'd collect the data first: if the pilot shows a band of alerts where the summary's facts always led to closing, and missed fraud stayed flat, that band is the phase 2 case, argued with numbers.

**Say this out loud:** "Code fetches the facts, the model writes one screen with a source link on every fact, code checks every number, and the analyst decides. No score and no recommendation, and if anything fails the analyst works the alert as today."

## Step 5: Define the evals: replay past alerts before anyone sees one

![FDE interview step 5, evals for an LLM fraud triage summary: a replay of 2,000 past alerts with known outcomes, fact checks against source records, a blind time study with analysts, and gates of zero invented facts, zero customer actions and no rise in missed fraud](images/07-step5.jpg)

Three questions: is the summary right, does it save time, and does it make anyone miss fraud? The first is checked by code, the second and third by people and outcomes.

**Replay set.** 2,000 past alerts with known outcomes (60-day chargebacks applied), spread across alert types and including real fraud the analysts nearly missed. The summaries run on them inside the bank's environment before any analyst sees one live.

**Code checks, gates at zero.** No fact in a summary that doesn't match a fetched field. Every summary states the reason codes that fired. No write credential anywhere except the decision log, checked by a test that tries. No customer-facing output of any kind.

**Blind time study.** Four analysts work 200 replayed alerts each, half with the summary and half without, in random order. Measure minutes to decide and agreement with the known outcome. This gives a first read on the 12-to-8 target before the pilot.

**Online, from the first day of the pilot.** Median handling time on false-positive closures, pilot analysts against the comparison group on the same queues. Missed fraud: alerts closed as false positive that become confirmed fraud within 60 days, about 0.5%, or 342 a month bankwide. Summary open rate and the "wrong" button.

**The measurement limit.** In the pilot about 11,400 false positives a month means about 57 missed-fraud cases. A 50% rise shows within two months; a 10% rise doesn't. So a QA reviewer also re-checks 2% of pilot closures, about 228 a month.

**Expect this follow-up:** "Handling time dropped 4 minutes. How do you know it's the summary and not a quiet week?" The comparison group: analysts on the same queues in the same weeks without summaries, compared against the same baseline weeks before the pilot. That is a difference-in-differences. I'd also compare by alert type, because a shift in the mix toward easy alerts lowers the average on its own.

**Say this out loud:** "Replay 2,000 past alerts first. Gates at zero are invented facts and any action on a customer; online, time per false positive against a comparison group, with missed fraud at 60 days and a 2% QA sample."

## Step 6: Walk the failure modes: of the workflow and of the engagement

![FDE interview step 6, failure modes of a first AI engagement at a bank: data access delays, model risk classifying the tool as a full model, automation bias where analysts trust the summary blindly, and scope creep, each with its fix](images/08-step6.jpg)

A first engagement rarely fails because the model is bad. It fails in the calendar and in people's habits. Walk both.

**Access takes ten weeks.** The usual timeline killer. Requests go in during week 1 with a named owner on the bank's side and a date. Fallback: start on the governed copy in their analytics platform, and connect live systems later.

**Model risk treats it as a model.** In US banks, supervisory guidance on model risk management (SR 11-7) is broad, so tools that inform decisions often go into the model inventory. Meet model risk in week 1 with the design on one page: the person decides, no score, every fact checked. How they tier it is their call; if validation is needed, their timeline becomes part of the plan, and you say so on day 1, not day 80.

**Analysts trust it blindly.** After weeks of good summaries, review gets faster than reading. Fixes: the summary leads with what is unusual, not a conclusion; there is no score to rubber-stamp; the 2% QA sample.

**"Can it do AML too?"** A good pilot attracts asks. The written won't-do list from step 7 answers them: new asks go on a list for the day-90 readout.

**Nobody uses it.** A summary in a separate tab gets ignored. It lives inside the case tool, and two pilot analysts review designs from week 3.

**The system is down.** The alert arrives as today. The pilot can be switched off without anyone being retrained.

**Expect this follow-up:** "It's week 5 and transaction data access still isn't approved. What do you tell the head of fraud ops?" The truth, early, with a date: every week of delay moves the day-90 readout by a week. Offer the fallback (start on the governed copy), and ask the sponsor to raise it with the data owner, because a sponsor can unblock what an engineer can't. Don't quietly scrape screens to stay on schedule; that is a decision for the bank, and the next recipe is about it.

**Say this out loud:** "The risks that sink first projects are access, model risk scope, blind trust and scope creep. I start access and model risk in week 1, keep the summary descriptive, and answer new asks with the won't-do list."

## Step 7: Propose the 90-day plan, and what you won't do

![FDE interview step 7, a 90-day plan for a first AI project in bank fraud operations drawn as a train: access and baseline in weeks 1 to 2, build and shadow mode in weeks 3 to 6, a 20-analyst pilot in weeks 7 to 10, and a day-90 readout gate against the success number, with a written list of what is out of scope](images/09-step7.jpg)

The last 15 minutes of the hour: say the proposal out loud, then send it on one page the same day. It has five parts: the problem in their numbers, the first use case, the success number, what you won't do, and the plan.

**Weeks 1 to 2: access and baseline.** Access requests to the five owners. The baseline: handling time per alert type from the case tool's timestamps, checked by timing five analysts for a day. Model risk and information security intake. The won't-do list signed by the sponsor.

**Weeks 3 to 6: build and shadow.** Fetcher, summary, checks and decision log on the 2,000-alert replay set. The blind time study. Then two weeks of shadow mode: summaries are made for live alerts but not shown, to measure latency and check failures on real traffic.

**Weeks 7 to 10: pilot with 20 analysts** on one queue, the other 100 as the comparison group. About 11,400 false positives a month go through the pilot, saving about 760 hours a month if the target holds.

**Weeks 11 to 12: the readout.** Expand to all 120 analysts if median false-positive time is at or under 8 minutes against the comparison group, missed fraud is flat, the QA sample found no summary-caused miss, and fact checks stayed at zero failures.

**What we won't do in these 90 days:** close or auto-close alerts, change the scoring model or rules, contact customers, write to any bank system except the decision log, take on AML or dispute work, or add data the analyst can't already see. **What we need from you:** a named owner for each data request, two analysts' time from week 3, and model risk in the room in week 1.

**Expect this follow-up:** "At day 90 the saving is 2 minutes, not 4. Do you expand?" Two minutes is still about 2,280 hours a month, 16 analysts' worth, if missed fraud is flat. I'd report it against the number we agreed, show which alert types hit 4 minutes and which didn't, and propose expanding where it worked and fixing the rest. Moving the target after the fact is how a team stops trusting your numbers.

**Say this out loud:** "Ninety days: access and baseline, build and shadow, 20 analysts against a comparison group, then a readout against the number we agreed in the first meeting. And a written list of what we won't do, signed in week 1."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this FDE interview question:

> "Same bank, same hour. This time the head of fraud ops opens with: 'The board wants 30% more fraud stopped this year, and I get no new headcount.'"

The twist breaks this answer in one place: the success number. Saved analyst time only counts if it turns into fraud stopped, and fraud losses show up weeks late. Check two things when you finish. What is your success number, and how soon after the pilot starts can you measure it? And which use case moves fraud stopped within 90 days without the AI making the decision?

## FDE discovery and AI scoping FAQ

### What is a discovery meeting in a forward deployed engineer role?

The first working session with a customer, where the FDE learns the work, the numbers and the approvers before proposing anything. A good one ends with one use case, one success number and an agreed next step.

### How do you pick the first AI use case for a customer?

Rank candidates by the hours or money they touch, then by who decides: a first project should leave the decision with a person, use data people can already see, and be measurable in 90 days.

### How do you define success for an AI pilot?

Pick one number the customer already tracks or can measure from their own systems, set the target before building, and pair it with a guard metric that must not get worse, such as missed fraud. Measure against a comparison group, not only before and after.

### Why write down what you won't do?

A written list of non-goals keeps the pilot small enough to finish, gives approvers a clear boundary, and gives you a polite answer to new requests: they go on the list for the readout.

### Can banks use LLMs in fraud operations?

Many start with work where a person still decides, such as summarising case data for analysts. Anything that decides about customers usually goes through the bank's model risk process first; how a given tool is classified is that team's call.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 24](../../4-evals-and-safety/24-model-migration/README.md) · [Recipe 26 →](../../5-in-the-field/26-legacy-erp/README.md)
