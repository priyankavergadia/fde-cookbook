# Recipe 26: Connect AI to a 25-Year-Old ERP With No API

[All recipes](../../README.md) · In the field · [Also on Substack](https://priyankavergadia.substack.com/p/connect-ai-to-a-25-year-old-erp-with)

**▶ [Run the app for this recipe](../../../../apps/26-legacy-erp/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: integrate an AI workflow with a 25-year-old on-premises ERP that has no API, using a read replica, file drops, an agent inside the customer network and a safe write-back path](images/01-cover.jpg)

## The interview question

> "The customer's system of record is a 25-year-old ERP with no API, running on premises. Your AI workflow needs its data. Design the integration."

**The short answer:** read from a copy, never from the live ERP: a read replica (or log-based change capture) for the few tables that must be fresh, such as stock, and nightly file drops for slow-changing master data. Run a small connector agent inside the customer's network that only makes outbound connections, uses credentials their team creates and holds, and sends only the columns the workflow needs. Write back through the ERP's own import or order-entry path, never into its tables, from a queue that a person approves, with an idempotency key so a retry can't create a second order. Then reconcile every write against the replica.

## The whole answer on one page

![One-page AI system design interview answer for integrating an AI workflow with a legacy on-premises ERP: clarify the system of record and access, the stock staleness budget, the 14 tables that matter, architecture with read replica, outbound-only agent and approved write-back queue, evals replayed against ERP history, failure modes and a 12-week rollout](images/02-onepage.jpg)

## Step 1: Clarify what the ERP is, what the workflow needs, and who holds the keys

![AI system design interview step 1, clarify requirements for a legacy ERP integration: an old green-screen terminal shown as a museum exhibit with placards for system of record, no API, on premises and who holds the keys, plus the people who can refuse access](images/03-step1.jpg)

Start as on Recipe 1: who uses it, what it does, what a wrong answer costs. Then ask the questions that decide the integration, because "no API" hides at least four different situations.

**Users and scope.** About 40 customer service reps handle 1,500 purchase orders a day, 8 lines each on average. Version one reads purchase orders and drafts sales orders and replies; a rep approves every order before it reaches the ERP. It does not change prices, release credit holds or touch invoicing.

**What is underneath.** What database does the ERP keep its data in, and can the database team make a read-only copy? Does the ERP have any batch import, such as an EDI inbound order or a nightly load file? The answers rank the options: a relational database underneath means a replica is possible; a batch import means a safe write path exists; only screens means screen automation, and the design gets much more careful.

**What the workflow reads and writes.** List it field by field, not table by table: item number, description, unit price for this customer, stock on hand by warehouse, the customer's terms and credit status, open orders. Writes: one new sales order and its lines. Nothing else is written, ever.

**Who holds the keys.** We will not get production credentials, and we should not want them. Ask who creates a read-only account, who approves a firewall change, how often the change board meets, and whether a test copy exists.

**What wrong costs.** A draft with the wrong price costs a rep a minute. An order entered twice ships twice and is invoiced twice. A slow query during the month-end close can stall finance. The last two are the ones to design against.

**Expect this follow-up:** "The vendor offers to build you an API for a large fee and six months. Do you take it?" Not on the critical path. I'd start with what the customer can approve in weeks, a replica and their existing import, and treat the vendor API as a later replacement behind the same connector interface. If the API arrives, only the connector changes; the workflow and the approval queue stay as they are.

**Say this out loud:** "Before architecture I need four answers: what database sits under the ERP, whether it has any import path, what exact fields we read and write, and who creates the accounts and approves the network change. Those decide the integration, not the model."

## Step 2: Estimate the load, then how stale the data may be

![AI system design interview step 2, the deciding number for a legacy ERP integration drawn as milk bottles of different freshness: a nightly file 12 hours old bounces 22% of orders, a stock-only file drop every 15 minutes bounces 0.35%, a read replica 2 minutes behind bounces 0.07%, against a staleness budget of 30 minutes](images/04-step2.jpg)

The load is small and the model is cheap. The number that picks the integration method is how old the data may be when the workflow reads it.

**Load.** 1,500 purchase orders a day at 8 lines is 12,000 order lines. Each line needs about three lookups (stock, price, customer terms): 36,000 reads a day. At about 7,000 tokens in and 1,200 out per order, and example prices of \$3 and \$15 per million tokens, the model costs \$58.50 a day, about 4 cents an order. The model will not decide anything.

**Why not screens for reads.** A lookup through a green screen takes about 12 seconds. 36,000 of them is 120 hours of screen time a day: 12 bot sessions running all business day, each an ERP login on an old server. A replica answers in milliseconds with no load on the live ERP.

**The deciding number: the staleness budget.** Say 6% of stocked items flip between in stock and short on a normal day; the customer can measure this from the ERP's own transaction history. A nightly export runs at 1 AM, and the average order arrives around 1 PM, so the data is 12 hours old. Then 3% of lines have a wrong stock answer, and an 8-line order has at least one wrong line 22% of the time. That is 324 orders a day that the ERP rejects or a rep must rework, about 32 rep-hours a day at 6 minutes each.

Work backwards: to keep bounced orders under 1%, stock may be at most about 30 minutes old. A nightly file can't do that. A replica 2 minutes behind bounces 0.07% of orders, about one a day. So the answer splits by table: stock and open orders from a replica, item master, prices and customers from a nightly file, which change rarely and are caught at approval.

The assumption to state: 6% is a guess, and the budget scales with it.

**Expect this follow-up:** "The DBA refuses a replica. Now what?" Ask for a small, frequent file instead of a big nightly one. Stock is only about 40,000 rows, a few megabytes, so an ERP report that exports it every 15 minutes is cheap. Data is then 10.5 minutes old on average and 0.35% of orders bounce, inside the budget. The nightly file stays for everything else.

**Say this out loud:** "The model is 4 cents an order, so it won't decide anything. Staleness does: with 6% of items flipping a day, 12-hour-old stock bounces 22% of orders, and keeping that under 1% needs data under 30 minutes old. That rules out the nightly file for stock, and only for stock."

## Step 3: Map the data: 14 tables out of 1,800, and what each one means

![AI system design interview step 3, data mapping for a legacy ERP integration drawn as a library card catalog with 1,800 drawers and 14 pulled out, split into a read replica path for stock, open orders and credit and a nightly file path for items, prices and customers, with a date decoder showing 126360 as December 26, 2026](images/05-step3.jpg)

On most days this step lists sources and owners. Today the source is one system with 1,800 tables, cryptic names and no documentation, and the job is to find the 14 that matter and learn what they mean.

**Find the tables.** Ask for a schema dump: table and column names and types from the database's catalog, no rows. Then spend a few hours with the one person who knows the ERP, usually someone in finance or IT who has been there 15 years, and trace one real order from screen to table. Book their time in week one.

**Learn the encodings.** Old ERPs store meaning in codes. Status is a single letter. Quantities may carry implied decimals. Some store dates as six-digit numbers in a century, year, day-of-year format, so 126360 is December 26, 2026. Decode all of it once, in the connector, into one documented model, and test every rule against rows the ERP person has checked.

**Two paths by freshness.** From the replica: stock by warehouse, open orders and lines, credit status. From the nightly file drop: items, customer-specific prices, customers and ship-to addresses. Each file arrives with a manifest of row counts and a checksum, and a file that doesn't match is rejected whole, never loaded halfway.

**Only what is needed leaves.** The connector selects named columns, not whole tables. Cost prices, margins and employee data never leave the network, even if they sit in the same table. The customer's data owner signs that list.

**Development without production data.** We build against a masked copy of the ERP database or synthetic rows shaped like the schema dump. Production data is seen only by the connector, inside their network, after go-live.

**Expect this follow-up:** "Nobody can tell you what a column means. How do you find out safely?" Compare it with the screens: pick ten orders, read them on the green screen, and match each visible value to a column on the masked copy. Anything still unclear stays out of version one: a guessed meaning is how a draft gets the wrong unit of measure.

**Say this out loud:** "I need 14 of 1,800 tables. Fast-changing ones come from the replica, slow ones from a checked nightly file, codes and dates are decoded once in the connector, and only named columns ever leave their network."

## Step 4: Draw the request path (the architecture across the customer's firewall)

![AI system design interview step 4, architecture diagram of a legacy ERP integration: on-premises ERP, read replica and nightly file drop inside the customer network, a connector agent with an outbound-only connection to the AI order workflow, a rep approval queue, a write-back queue into the ERP's own order import, and a dashed failed-write path back to the rep](images/06-step4.jpg)

Now draw it, with one line for the customer's firewall. The choice the interviewer wants argued is how anything crosses that line, in each direction.

**Inside the network.** The ERP keeps running untouched. The DBA maintains a read replica from the database's own log, or turns on log-based change data capture, so the live ERP sees no query from us. A scheduled ERP report writes the nightly files to a share.

**The connector agent.** A small service on a VM the customer provides. It reads the replica and the files with an account their DBA created and keeps in their secret store; we never see the password. It decodes the data, keeps only the allowed columns, and serves two things: fresh lookups (stock for these items) and batches of master data. Its code is signed and pinned, and the customer can stop it.

**Outbound only.** The agent opens a TLS connection out through their proxy to our service and keeps it open; requests come down that connection, answers go back up. No inbound port, no VPN, no firewall hole pointing at the ERP. That one choice saves weeks of security review.

**The AI workflow.** In our cloud or theirs, as on Recipe 22. It extracts lines from the purchase order, matches customer part numbers to items, asks the agent for stock, prices and terms, and drafts the order and the reply. Matching is checked in code: every item must exist, every price must come from the price list, never from the model.

**The write-back path.** The rep approves the draft. The approved order goes into a write-back queue with an idempotency key, the customer's purchase order number plus our draft ID, stored in the ERP's customer PO field. The agent pulls from the queue and writes through the ERP's own import (an EDI inbound order or a batch order file), so the ERP's credit checks, pricing and allocation all run. Before any retry, it checks the replica for an order with that key.

**Confirmation and failure.** The reply to the customer goes out only after the order appears in the replica with an ERP order number. If the ERP rejects it, the reason goes back to the rep's queue: the dashed path. Screen automation is the last resort for writes, only where no import exists, and then through exactly the screens a clerk uses.

**Expect this follow-up:** "The ERP has no import at all. Do you write to the tables?" No. Writing to tables skips the business logic the ERP runs on entry, and nobody can list all of it. I'd use screen automation for the write only, about 4 bot sessions for 1,500 orders a day at 90 seconds each, reading the result back from the replica. Reads stay on the replica.

**Say this out loud:** "Reads come from a replica and files, never the live ERP. One agent inside their network connects outbound only, with credentials they hold. Writes go through a queue a rep approves and into the ERP's own import, keyed so a retry can't double an order."

## Step 5: Define the evals: replay the ERP's own history

![AI system design interview step 5, evals for a legacy ERP integration drawn as a light box with a draft order on tracing paper laid over the order a rep entered, mismatches circled, and three counters at zero for duplicate orders, writes without approval and unexplained gaps](images/07-step5.jpg)

This system has a gift most AI systems don't: years of labelled data.

**The golden set.** Take 500 past purchase orders with the sales orders reps entered for them, from the masked copy, spread across customers, formats (email, PDF, scanned fax) and odd cases (customer part numbers, partial shipments, split warehouses). Score drafts line by line; a line is right only if item, quantity, unit, price, ship-to and date all match.

**Connector tests, deterministic.** Every decoding rule has a test against rows the ERP person checked: dates, implied decimals, status codes. A file whose counts or checksum don't match its manifest must be rejected. A nightly schema check fails loudly if a mapped column changes.

**Gates at zero.** No duplicate order: a test retries every write and kills the agent mid-write, and the ERP must still hold exactly one order per key. No write without an approval record. No approved order missing: every day, approved drafts are reconciled against orders in the replica carrying our key, and the unexplained gap must be zero. No disallowed column leaves the network: a test scans what the agent sends.

**Freshness, as a metric.** Replica lag is measured all day, alarmed at 10 minutes, with 30 as the budget from step 2. Bounced orders and the ERP's rejection reasons are tracked daily: they test the 6% guess.

**Expect this follow-up:** "Reps entered some of those historic orders wrong. Isn't your answer key noisy?" Yes, a little. Disagreements between draft and history are reviewed by a senior rep, and where history was wrong we fix the label and keep the case, because those are the hardest examples. The gates at zero don't depend on labels at all, which is why they're the release gates.

**Say this out loud:** "The ERP's history is my eval set: 500 past orders replayed, scored line by line against what reps entered. The release gates are at zero: no duplicate orders, no unapproved writes, and every approved order reconciled against the replica every day."

## Step 6: Walk the failure modes: lag, a moved field, month-end, a double order

![AI system design interview step 6, failure modes of a legacy ERP integration drawn as a car dashboard with four warning lights: replica lagging, ERP patch moved a field, month-end freeze and duplicate order on retry, each with a fix](images/08-step6.jpg)

Walk each component and ask what happens when it is wrong, slow or gone. The rule here: when in doubt, stop writing and fall back to the rep, never to stale data.

**Replica falls behind.** Lag past 30 minutes means the stock budget is blown. Drafts show stock as unknown and the rep checks the green screen, the way they work today. Drafting with stale stock and hoping is how 22% of orders bounce.

**An ERP patch moves a field.** The nightly schema check catches it; that mapping stops and its owner is alerted. Screen bots are worse: a moved field on a screen breaks them silently, which is a second reason to keep them off the read path.

**Month-end close.** Finance freezes order entry for a few hours and runs heavy batch jobs. The write queue holds, nothing is lost, and the replica keeps reads off the live system. Ask for the close calendar in week one and put it in the queue's schedule.

**A retry creates a second order.** The agent sends an order, the connection drops before the answer, and it retries. Without a key the customer gets two shipments. With the key in the customer PO field, the agent checks the replica first, and the daily reconcile catches anything that slips.

**The agent goes offline.** Approved orders wait in the queue, drafts fall back to manual lookups, and an alert reaches both our on-call and their IT contact.

**Expect this follow-up:** "A rep changes an order in the ERP after your system wrote it. Whose version wins?" The ERP's, always: it is the system of record. Our system never updates an order it already wrote; it reads the change from the replica and shows the rep the current state. Two-way sync is safe only when one side owns each record.

**Say this out loud:** "When the replica lags, drafts show stock as unknown instead of guessing. Writes stop for month-end and wait in the queue. A retry checks for its key before writing, and the ERP wins every disagreement."

## Step 7: Plan the rollout: file the approvals in week one

![AI system design interview step 7, rollout of a legacy ERP integration drawn as a chocolate bar of 12 weekly squares, 8 for access and integration, 3 for the AI workflow and 1 for training, with stages for shadow mode, one sales desk and all desks, a gate on reconciliation and a pause-writes switch](images/09-step7.jpg)

This is where most of the timeline goes, so plan it like the critical path it is.

**Where the time goes.** Four approvals: the security review of the agent, the outbound firewall rule, the read-only database account and replica, and the write path through the import. If the change board meets every two weeks and each request waits for the last, that is 8 weeks before the first real row. In an illustrative 12-week plan, 8 weeks are access and integration, 3 are the AI workflow, and 1 is training: two thirds of the schedule is not AI.

**So file everything in week one.** Submit all four requests together, with the data-flow diagram, the column list and the agent's network behaviour on one page.

**Shadow mode, read only.** The workflow drafts every order for two weeks and writes nothing. Each draft is compared with what the rep entered.

**One sales desk, with writes.** About 300 orders a day, every one approved by a rep, two weeks. The gate: zero duplicates, zero unexplained reconcile gaps, bounced orders under 1%, and sign-off from the ERP owner and the sales operations lead.

**Then all desks.** A pause-writes switch stops the queue without stopping drafts. Version one leaves out price changes, credit releases, returns and automatic sending of orders.

**Expect this follow-up:** "It's week 6 and the replica still isn't approved. What do you tell the sponsor?" That the AI part is ready on masked data, and that we can start shadow mode on the 15-minute stock file from step 2 while the replica waits. I'd show the bounce rate that file gives, 0.35%, so the sponsor sees the fallback costs little and keeps the project moving.

**Say this out loud:** "Two thirds of this plan is access and integration, so I file all four approvals in week one and build on a masked copy. Then two weeks of read-only shadow mode, one desk with approved writes, and all desks only when duplicates and reconcile gaps stay at zero."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same distributor, same ERP, but its data sits in the vendor's own file format, not a database. There is no replica: only nightly reports and the green screens."

The twist breaks this answer in one place: the fresh path. Stock must still be under 30 minutes old, and the screens are the only live source. Check two things when you finish. Which lookups would you send to the screens, and how many bot sessions does that need (hint: not every line is on a tight item)? And what stops the reply to the customer from promising stock that the nightly report says is there?

## Legacy ERP integration FAQ

### How do you integrate AI with a legacy ERP that has no API?

Read from a copy: a database read replica or change data capture for fast-changing data, and file drops for the rest. Write back through the ERP's own import or order-entry screens, from a queue a person approves, never directly into its tables.

### Should you use RPA or screen automation for ERP integration?

Use it as a last resort, mainly for writes when no import exists. It is slow, uses ERP licenses and breaks when a screen changes; for reads, a replica or file drop is faster and safer.

### How do you deploy an AI integration inside a customer's network?

Run a small connector agent on a machine they provide, with signed and pinned versions, that only makes outbound TLS connections through their proxy. No inbound ports or VPN means a much shorter security review.

### How do you build an integration without production credentials?

The customer's team creates a read-only account and keeps it in their secret store, where only the agent reads it. You develop against a masked copy or synthetic data shaped like a schema dump.

### How do you write back to an ERP safely?

Send each write with an idempotency key stored in a field the ERP keeps, check for that key before any retry, and reconcile every approved write against the replica daily. The ERP wins every disagreement.

### Why does legacy integration take most of an FDE project's timeline?

Because the work waits on approvals: security reviews, firewall changes, database accounts, often through a change board that meets every week or two. Filing them all on day one is the biggest schedule win.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 25](../../5-in-the-field/25-vague-ask-scope/README.md) · [Recipe 27 →](../../5-in-the-field/27-llm-ranking/README.md)
