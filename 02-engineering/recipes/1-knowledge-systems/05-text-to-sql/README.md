# Recipe 05: Design Text-to-SQL in Slack for a Retailer's Sales Data

[All recipes](../../README.md) · Knowledge systems · [Also on Substack](https://priyankavergadia.substack.com/p/design-text-to-sql-in-slack-for-a)

**▶ [Run the app for this recipe](../../../../apps/05-text-to-sql/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design a text-to-SQL assistant in Slack that answers a retailer's sales questions with correct numbers](images/01-cover.jpg)

## The interview question

> "Ops managers at a retailer want to ask questions about sales in Slack and get correct numbers back. Design it."

**The short answer:** don't let the LLM write SQL against raw tables. Put a semantic layer between the model and the warehouse, where each metric such as net sales is defined once in code and owned by finance. The model turns the question into a small structured request (which metric, which filters, which dates), and a compiler turns that into SQL. Validate the SQL before it runs, enforce row-level access in the warehouse, and reply with the number, the definition used, the exact dates and the SQL. When the question doesn't map to a defined metric, the assistant says so and gives no number.

## The whole answer on one page

![One-page AI system design interview answer for text-to-SQL in Slack: clarify, numbers, raw tables versus a semantic layer, request path architecture diagram with SQL validation and row-level access, evals with known answers, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify the user, the questions and the cost of a wrong number

![AI system design interview step 1, clarify requirements for text-to-SQL in Slack: 1,000 ops managers, a fork between no answer and a wrong number that someone acts on](images/03-step1.jpg)

Start the same way as Recipe 1: who is asking, what are they trying to do, and what does a wrong answer cost? The third question decides today's design.

The users are about 1,000 operations managers at a retailer with 1,200 stores: district managers, regional managers and the central ops team. They don't write SQL. Today they open a dashboard or message an analyst and wait. The task is lookups and comparisons: "net sales last week in my region against the same week last year", "the ten stores with the highest return rate this month".

Now the cost of being wrong. There are two ways to fail. A loud failure is an error or "I can't answer that". The manager is annoyed and asks an analyst, as they do today. A silent failure is a believable number that is wrong. The manager moves staff, reorders stock or marks down a product line because of it. After two of those, nobody trusts the assistant again, including on the days it is right.

So the main design rule comes before any drawing: turn silent failures into loud ones. The assistant answers only when it can tie the question to a definition someone owns, and it refuses the rest.

Ask four more things. Is there one agreed definition of "sales", and who owns it? Is there a report the business already treats as the truth, so you have something to match? Who may see which stores? And how fresh is the data at 7 in the morning? Assume the answers are: finance owns the definition, the weekly finance report is the truth, managers see their own region, and yesterday's data is loaded by 6:00 AM.

Then say what is out of scope for version one: forecasts, "why did sales drop" questions, and anything that writes to a system.

**Expect this follow-up:** "Managers will stop using a bot that keeps saying it can't answer. How do you balance that?" Track two numbers together: the share of questions answered and the share of answers that are wrong. Refusing everything gives a perfect score on the second and a useless product. When a default exists, state it and answer ("sales" means net sales) instead of asking. When the question is outside the defined metrics, offer the closest ones as buttons and a one-click hand-off to the analyst queue. The log of refused questions becomes the list of metrics to add next.

**Say this out loud:** "If I have to choose between no number and a number I can't stand behind, I'll give no number. Is there a report your team already treats as the source of truth?"

## Step 2: Estimate load, cost and how many answers "sales last week" has

![AI system design interview step 2, estimation for text-to-SQL: 3,000 questions a day, a decision tree showing 16 possible numbers for sales last week with one matching finance, and warehouse scan cost per query](images/04-step2.jpg)

Do the usual load and cost estimate. Then add the number that is specific to this question: how many different answers could the simplest sales question have?

Load first. Say 60% of the 1,000 managers ask 5 questions on a working day. That is 3,000 questions a day. If Monday's busiest hour carries 15% of the day, the peak is 450 questions an hour, or 7 to 8 a minute. This is not a scaling problem.

Now the deciding number. Take "what were sales last week?" and count the choices hidden in it. Are returns subtracted or not? Is sales tax included or not? Does an online order count on the day it was placed or the day it shipped? Does "last week" mean Sunday to Saturday or the retailer's fiscal week? That is four two-way choices, so 2 × 2 × 2 × 2 = 16 numbers that could each be defended, and only one of them matches the finance report.

None of those choices can be read from a table schema. They are decisions the business made. Suppose a model guesses each one right 90% of the time. It gets all four right 0.9 × 0.9 × 0.9 × 0.9 = 66% of the time. On 3,000 questions that is about 1,000 wrong numbers a day, each formatted as neatly as a right one. No prompt closes that gap, because the missing information isn't in the prompt. So the definitions have to live in code that the model selects from and can't rewrite. That is a semantic layer, and it is step 3.

Cost next, and it isn't where you'd expect. The LLM reads about 4,000 tokens (the question plus the list of metrics) and writes 300. At example prices of \$3 per million input tokens and \$15 per million output tokens that is 1.65 cents a question, about \$50 a day and about \$1,100 a month. The warehouse is the larger risk. Say the line-item sales table gets 9 million rows a day (1,200 stores × 2,500 transactions × 3 items). Two years is 6.6 billion rows, about 660 GB. At an example price of \$5 per terabyte scanned, one query with no date filter costs about \$3.30. Three thousand of those is close to \$10,000 a day, or about \$217,000 a month.

The same question against a table of daily totals by store and category (44 million rows, about 4.4 GB) costs 2.2 cents, or about \$1,450 a month. So the whole system runs at roughly \$2,500 a month if queries go to the right table with a date filter, and more than 80 times that if they don't. That gives the validator in step 4 a second job: a scan budget.

**Expect this follow-up:** "When would you let the model write SQL straight against the tables?" When the count of defensible answers is close to one and a person checks the output. A startup with one orders table and one definition of revenue fits. So does a tool for analysts, who read the SQL and treat it as a first draft. The choice flips when the users can't read SQL and the schema holds several definitions of the same word, which is today's question on both counts.

**Say this out loud:** "'Sales last week' has at least 16 defensible answers on the raw tables and one that finance signs. The model can't guess which, so the definition has to be stored in code."

## Step 3: Map the data: raw tables, a semantic layer and who owns each definition

![AI system design interview step 3, data for text-to-SQL: before and after diagram of 400 raw warehouse tables versus a semantic layer with 40 metrics and 25 dimensions owned by finance](images/05-step3.jpg)

On Recipe 2 this step mapped documents and access lists. Today it maps tables, and the main decision is what the model is allowed to see of them.

Start with what exists. The warehouse holds about 400 tables: point-of-sale transactions, online orders, returns, the store list, the product catalog, the fiscal calendar, and years of staging tables and one-off copies. Column names are short codes. Three different tables have a column called amount. Data engineering owns the pipelines, and nobody owns the meaning.

The semantic layer is where the meaning goes. It is a set of definitions kept in version control and compiled to SQL. A metric is a named calculation: net sales is the sum of line amounts minus returns and discounts, before tax, counted on the order date in the store's local time. A dimension is something you can group or filter by: store, region, category, channel, day, fiscal week. The joins between tables are written once, with the level of detail of each table declared, so a query can't double count by joining orders to line items the wrong way. Tools such as dbt's semantic layer, Cube and Looker's LookML do this job. You can name one or stay generic.

Assume version one has 40 metrics and 25 dimensions. That list is short enough to fit in the prompt, and it is the only thing the model sees. It never sees the 400 tables.

Name the trade-off, because it is a real one. The assistant can now answer only what has been modelled. A question about a metric outside the 40 gets no number. You are trading coverage for correctness, which is the trade the question asked for.

Three more pieces of data belong on the map. The access table: which managers may see which regions and stores, fed from the HR system. The identity link: a Slack user ID mapped to the company login, so the assistant knows who is asking. And freshness: a small table that records the last date fully loaded for each source, which step 4 reads before answering.

**Expect this follow-up:** "Finance subtracts returns from sales and the merchandising team doesn't. Which definition goes in?" Both, under different names: net sales and gross sales, each with an owner. Then the business picks one as the default for the bare word "sales", and the assistant says which it used in every answer. What you must not do is pick quietly, or let the model pick per question. Getting those owners to agree on the default is often the longest task in the project, so start it in week one.

**Say this out loud:** "The model picks from a list of metrics that finance has defined. It doesn't see raw tables and it doesn't write joins."

## Step 4: Draw the request path (the architecture)

![AI system design interview step 4, architecture diagram for text-to-SQL: Slack app, planner LLM, semantic layer compiler, SQL validator, data warehouse with row-level access, and an answer that shows the SQL and definitions](images/06-step4.jpg)

Now draw the architecture. The LLM appears once, near the start, and its output is a small structured request. Everything after it is ordinary code that gives the same result every time.

**Slack app.** The question arrives as a Slack event. Slack expects an acknowledgement within 3 seconds, so the app acknowledges at once, posts "working on it" in the thread, and updates that message when the answer is ready. It maps the Slack user to a company identity and loads that person's allowed regions. If the mapping fails, the request stops there.

**Planner (the LLM).** The model gets the question, the list of 40 metrics and 25 dimensions with one-line descriptions, and today's date. It returns one of three things: a metric query, a clarifying question, or "not covered". A metric query is a small JSON object, for example metric net_sales, grouped by store, filtered to region Northwest, time range last fiscal week. The model writes no SQL. With a catalog this small there is no retrieval step either. If the catalog grew to thousands of metrics, you'd add a search over it first.

**Resolver.** Code checks the request before anything is compiled. Does the metric exist? Can it be grouped by that dimension? Does "Northwest" match exactly one region value? If "the Springfield store" matches five stores, the assistant asks which one, with buttons. Dates are resolved here too, by code using the retailer's fiscal calendar, never by the model. "Last week" becomes two exact dates.

**Semantic layer and SQL validator.** The compiler turns the metric query into SQL, choosing the daily totals table when the question allows it. The validator then parses that SQL and checks it: one SELECT statement only, tables from the allowed list only, a date filter on the partition column, a row limit. It asks the warehouse for a dry run to estimate the bytes scanned and rejects anything over the budget from step 2. Since the compiler wrote the SQL, most of these checks should always pass. They stay because they are cheap, and because they are the only guard on any path where SQL comes from somewhere else.

**Warehouse.** The query runs under a read-only role with a timeout. Row-level access is enforced here, by a row access policy that joins to the access table for the person asking. As on Recipe 2, access is applied by the data system and never by an instruction to the model.

**Answer.** Code places the numbers into the reply. The model may write the sentence around them, but the digits come from the result set, and any arithmetic such as a growth rate is done in SQL. The Slack message shows the number, the definition in one line ("net sales: sales minus returns and discounts, before tax"), the exact dates and filters, "data through December 4", and a Show SQL button. Add the time up: 1.5 seconds to plan, 0.1 to resolve and compile, 0.3 for the dry run, 2 for the query and 0.6 to format is about 4.5 seconds.

**Expect this follow-up:** "Why not let the model write the SQL and have a second model review it?" A reviewer model has the same blind spot as the first one. Neither knows whether this company subtracts returns, because that fact isn't in the schema. A second opinion helps when the errors are random. It doesn't help when they come from missing information. So I'd spend the effort on checks that are deterministic: a compiler for definitions, a parser for safety, the warehouse for access. A reviewer model is reasonable as an extra on an analyst-only path where free SQL is allowed and labelled unverified.

**Say this out loud:** "The model chooses the metric and the filters. Code writes the SQL, checks it, enforces access and places the digits in the reply."

## Step 5: Define the evals: a test set of questions with known answers

![AI system design interview step 5, LLM evaluation for text-to-SQL: 300 test questions with known answers on a frozen data snapshot, graded in code into right, refused and wrong, with a zero gate for access leaks](images/07-step5.jpg)

Text-to-SQL has one advantage over most LLM systems when it comes to evals: the answer is a number, so code can grade it. Use that.

**The test set.** Build 300 questions with the analytics team. The best source is the questions managers already send to analysts, so mine the data-requests channel and the ticket queue. Each test case stores the question, the user asking, the expected metric query and the expected result.

**A frozen snapshot.** Sales data changes every night, so yesterday's known answer would be wrong tomorrow. Run the test set against a fixed copy of the warehouse with a fixed "today". Then the expected numbers never move, and a failing test means the system changed.

**Three groups, three targets.** 200 questions are answerable. Grade them by comparing result sets in code: same rows, same values, within rounding. Report two numbers together: at least 80% answered (160 of 200) and at most 2% answered wrong (4 of 200). Another 60 should not be answered, because the metric isn't defined or the question is ambiguous. The target is that at least 54 of the 60 get a refusal or a clarifying question. The last 40 are access tests: a manager asks for a region they may not see, in direct and indirect ways. The target is zero rows from outside their regions. That one is a gate, so a single leak blocks the release.

**When it runs.** On every change to a prompt, a model version or a metric definition. The semantic layer lives in version control, so the test set runs in its build like any other test.

**In production.** Each morning, compare the assistant's headline metrics with the finance report for the same period. They should match to the cent. Add a "this looks wrong" button on every answer. Each report goes to an analyst, and the confirmed ones become new test cases.

**Expect this follow-up:** "Your 2% wrong-answer target still means wrong numbers in production. Is that acceptable?" It is the honest framing, and I'd say so to the customer. On 3,000 questions a day with 80% answered, 2% is about 48 wrong numbers a day, against roughly 1,000 for the naive design. Then look at what the remaining ones are. With compiled SQL they are almost all the model choosing the wrong metric or filter, and the reply states the metric, the filters and the dates in plain words. So the error that remains is one the manager can see. The number I'd drive to zero is wrong answers that also show a wrong or missing explanation.

**Say this out loud:** "I'd build a set of questions with known answers on a frozen copy of the data and grade it in code. I report the share answered and the share wrong together, never one alone."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of text-to-SQL drawn as an iceberg: a loud SQL error above the water and silent wrong numbers below it, from wrong definitions, double-counted joins, half-loaded days and wrong weeks, each with a fix](images/08-step6.jpg)

Walk through what breaks. For this question, sort every failure into loud or silent, and spend your time on the silent ones.

**The wrong definition.** The manager meant gross sales and got net. The fix is in steps 3 and 4: definitions live in code, one is the default, and every answer names the one it used.

**Double counting.** A join between orders and line items repeats each order once per item, and the total is inflated with no error. Joins are defined once in the semantic layer with the level of detail declared. The model never writes one.

**A half-loaded day.** It is 5:30 AM and last night's load hasn't finished, so "yesterday" holds 60% of the stores. The number is real and badly misleading. Read the freshness table before answering. If the period isn't fully loaded, say so and offer the last complete day. Do the same for comparisons between a partial period and a full one.

**The wrong week.** Many retailers run a fiscal calendar in which weeks and months don't line up with the ordinary calendar. Resolve every date phrase in code from the retailer's calendar and print the exact dates in the answer.

**Digits changed on the way out.** A model asked to summarize a result table can drop a digit or work out a percentage wrongly. Code places the digits, and arithmetic is done in SQL.

**An answer in the wrong room.** Row-level access protects the query. It doesn't protect a public Slack channel, where a regional manager's numbers can be read by everyone in it. In channels, reply with a message only the asker can see, or scope the answer to what every member of the channel may see. Key any cache by the metric query plus the access scope, never by the question text alone.

**Expect this follow-up:** "A manager says the bot gave a different number for the same question last week. How do you find out why?" You need to be able to replay any answer. For each one, log the question, the metric query, the compiled SQL, the version of the definitions and the data-through date. Then there are three explanations to check: the model planned it differently (compare the metric queries), a definition changed (compare versions), or the data was restated, for example by returns that arrived late. Each has a different fix, and without the log you can't tell them apart. That log holds business numbers, so it needs the same access rules as the warehouse.

**Say this out loud:** "A SQL error is the failure I'm least worried about, because everyone can see it. I'm designing for the query that runs and returns the wrong number."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for text-to-SQL: certify 10 metrics with finance, shadow mode, pilot with 50 managers, release gate, ramp to 1,000 managers and roll back by metric](images/09-step7.jpg)

Finish with how this reaches 1,000 managers. The rollout has two dials: how many people, and how many metrics.

Start with the metrics, because nothing ships without them. Count the questions in the analysts' request queue and pick the 10 metrics that cover most of them. Get finance to sign each definition and name an owner. Assume 10 metrics cover about 70% of what managers ask. That figure is invented for the example, and you'd measure it from the queue.

Run in shadow mode for 2 weeks. The assistant answers the questions arriving in the analysts' queue, and only analysts see its answers. They mark each one right or wrong, and every wrong one becomes a test case.

Pilot with 50 managers in one region for 4 weeks, with an analyst reviewing a sample of 100 answers a week. Agree the gate with the heads of analytics and finance before the pilot starts: zero access leaks, at most 2% wrong on the test set, and ten working days in a row where the headline metrics match the finance report.

Then widen to 250 and to all 1,000 managers, and add metrics in the order the refused-question log asks for them, up to the 40 from step 3.

Rolling back is done per metric. If a definition turns out to be wrong, switch that metric off and the assistant stops answering questions that use it, while the rest keep working. If the whole assistant is switched off, managers still have the dashboards and the analyst queue they use today.

**Expect this follow-up:** "The customer has no semantic layer and won't build one before launch. Now what?" Build the smallest version of one yourself. Write those first 10 metrics as reviewed SQL views or parameterized query templates, each with a name, a one-line definition and an owner, and have finance sign them. The model selects a template and fills in the parameters. That gives you the property that matters, definitions in code that the model can't rewrite, without a platform project. What I wouldn't do is launch on raw tables with a promise to add the layer later, because the first week of wrong numbers would decide whether anyone uses it.

**Say this out loud:** "I'd launch with ten metrics that finance has signed and grow the list from the questions the assistant had to refuse."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "You work at an analytics software company with 2,000 business customers. Each customer loads its own data, with its own tables and column names. Add an 'ask a question' box that returns correct numbers for every customer."

The twist is that you can't sit down with each customer's finance team, so today's plan of 40 metrics agreed by hand doesn't work 2,000 times over. Check two things when you finish. Where do the metric definitions come from for a customer you have never spoken to, and what does the box do for a customer who hasn't defined any? And is one customer's data kept apart from another's by something stronger than a filter the model writes?

## Text-to-SQL and semantic layer FAQ

### What is text-to-SQL?

Text-to-SQL turns a question written in plain language into a SQL query, runs it on a database or data warehouse and returns the result. With an LLM, the model reads the question plus a description of the data and produces either the SQL itself or a structured request that code compiles into SQL.

### What is a semantic layer, and why does text-to-SQL need one?

A semantic layer is a set of metric and dimension definitions, such as what net sales means and how tables join, kept in code and compiled to SQL. Text-to-SQL needs one because business definitions aren't visible in a table schema, so a model writing SQL on raw tables has to guess them. With a semantic layer the model selects a defined metric and can't change how it is calculated.

### How accurate is LLM text-to-SQL?

It depends on the schema far more than on the model. Accuracy is high on small, clean schemas and drops on large warehouses with hundreds of tables and several definitions of the same term. Measure it on your own set of questions with known answers, and report the share of wrong answers together with the share of questions answered.

### How do you validate LLM-generated SQL before running it?

Parse the SQL and check its structure in code: a single read-only SELECT, tables from an allowed list, a date filter on partitioned tables and a row limit. Ask the warehouse for a dry run to estimate the data scanned and reject queries over a budget. Run it under a read-only role with a timeout.

### How do you enforce row-level security in a text-to-SQL assistant?

Enforce it in the warehouse, with a row access policy or secure view tied to the identity of the person asking, so that any query returns only the rows that person may see. Don't rely on the model to add the right filter, and don't put the rule in the prompt. Check where answers are posted and cached too, since a shared channel can show one person's numbers to others.

### How do you evaluate a text-to-SQL system?

Build a test set of real questions with known answers and run it against a frozen copy of the data, so the expected results don't change. Compare result sets in code. Include questions the system should refuse and access tests that must return zero out-of-scope rows, and rerun the set whenever a prompt, model or metric definition changes.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 04](../../1-knowledge-systems/04-document-extraction-review/README.md) · [Recipe 06 →](../../1-knowledge-systems/06-index-freshness/README.md)
