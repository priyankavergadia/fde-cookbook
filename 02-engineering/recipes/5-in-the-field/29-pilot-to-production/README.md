# Recipe 29: Take an AI Pilot From 20 Users to 8,000 in Six Countries

[All recipes](../../README.md) · In the field · [Also on Substack](https://priyankavergadia.substack.com/p/take-an-ai-pilot-from-20-users-to)

**▶ [Run the app for this recipe](../../../../apps/29-pilot-to-production/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: roll out an AI assistant pilot from 20 users to 8,000 employees in six countries with staged waves, champions, support desk capacity, regional deployments and a hand-over to the customer's team](images/01-cover.jpg)

## The interview question

> "Your pilot works for 20 friendly users. Plan the rollout to 8,000 employees in six countries."

**The short answer:** treat the rollout as a system with its own capacity limit. Estimate how many support tickets new users file in their first week, compare it with what the service desk and the owning team can absorb, and let that set the size of each wave: here about 2,000 people, not 8,000. Roll out by country and site behind feature flags, with one trained champion for every 50 users, a support path with a runbook and an escalation route, and a gate before each wave on tickets, per-language quality and adoption. Run each data region as its own deployment, agree telemetry with legal and employee representatives before launch, and plan the hand-over to the customer's own team from week one, because the FDE leaves.

## The whole answer on one page

![One-page AI system design interview answer for rolling out an AI assistant pilot to 8,000 employees in six countries: who the real users are, support tickets per wave against desk capacity, per-country policies and telemetry rules, production architecture with SSO, regional deployments, feature flags and a support desk, adoption and outcome evals, failure modes and a staged rollout with hand-over](images/02-onepage.jpg)

## Step 1: Clarify why the pilot worked and who the 8,000 really are

![AI system design interview step 1, clarify a pilot-to-production rollout drawn as a greenhouse with 20 friendly pilot users next to an open field of 8,000 employees, with tags for six countries, six languages, shared kiosks and who owns it after the FDE leaves](images/03-step1.jpg)

Start as on Recipe 1, with users and what wrong costs. But the first real question is why the pilot worked, because a rollout that copies a pilot copies its hidden advantages too.

**Why the pilot worked.** List its advantages honestly. 20 volunteers from HQ IT and HR, all in English, on laptops, asking questions they chose, with the FDE fixing problems the same day. The knowledge base held HQ's documents only. None of it survives scale.

**Who the 8,000 are.** How many per country and site? Office or plant? Shared kiosks or own devices, and does single sign-on work on those kiosks? Which languages do they actually read policy in? Which employee groups have different rules: unionised plants, contractors, part-time staff?

**What success means.** Ask the sponsor for an outcome, not a usage count: fewer how-to tickets to the HR and IT service desks, a faster answer for a shift worker who can't call HR during the day. Agree it before launch, as on Recipe 25.

**Who can say no.** Data protection and legal in each country, the works councils or other employee representatives where they exist, the service desk manager whose team will take the tickets, and each country's HR lead who owns the policies. List them by name in week one.

**Who owns it after us.** The question most plans skip. Which team runs it in production, who is on call, who updates policy content in each country, and who has budget for it next year? If nobody can answer, that is the first risk to raise.

**Expect this follow-up:** "The sponsor says the pilot proves it works, so just turn it on everywhere. How do you push back?" Agree with the result and question what it measured. The pilot proved the answers are good for 20 English-speaking volunteers with the FDE on hand; it says nothing about 960 first-week tickets, Polish policy documents or kiosk logins. I'd offer a date for everyone, about ten weeks out, and show the support number from step 2 that sets it.

**Say this out loud:** "Before planning waves I want to know why the pilot worked, because those advantages disappear at scale: volunteers, one language, laptops and me on call. Then who the 8,000 are by country, site and device, what outcome the sponsor will judge us on, and who owns this after I leave."

## Step 2: Estimate the support load: the number that sizes each wave

![AI system design interview step 2, the deciding number for an AI rollout drawn as two sinks: all 8,000 users at once overflows with 960 first-week support tickets above a 300-a-week capacity line, while a wave of 2,000 users fills it to 300 including tickets from earlier waves](images/04-step2.jpg)

The model bill is small. The number that decides the plan is how many tickets new users create, against how many the support path can absorb.

**Cost first, briefly.** Say 40% of employees use it on a given day, 3,200 people asking 4 questions each: 12,800 questions a day. At about 4,000 tokens in and 500 out, and example prices of \$3 and \$15 per million tokens, that is about 2 cents a question, \$250 a day, about \$5,500 a month, 69 cents per employee. Cost will not decide anything.

**The deciding number: first-week tickets per 1,000 new users.** The pilot filed 1 ticket from 20 users, 50 per 1,000. Don't use it: those users were friendly and had the FDE. Ask the service desk for its history from the last company-wide tool rollout; say it was 120 tickets per 1,000 new users in the first week (login on kiosks, "it gave me the wrong answer", "is this allowed?"), falling to about 10 per 1,000 per week after that.

**The capacity.** The desk can reserve 300 tickets a week for the assistant, and about 20% of those need the owning team, which can take 60 escalations a week. All 8,000 at once means 960 tickets and 192 escalations in week one, 3.2 times what either can absorb. At the pilot's rate it would have looked like 400, only 1.3 times over: that gap is the cost of trusting friendly users.

**Work backwards.** A wave can be at most (300 minus 10 per 1,000 already live) divided by 120 per 1,000: 2,500 people at the start, 2,000 once 6,000 are live. So the plan is waves of 500, 1,500, 2,000, 2,000 and 2,000, two weeks apart, which load the desk with about 58, 185, 260, 280 and 300 tickets. The last wave fills it exactly, so it goes only if earlier waves came in at or under 120.

The assumption to state: 120 is borrowed from another tool. Wave 1 is small so you can measure the real rate and resize the rest.

**Expect this follow-up:** "The sponsor wants it done in four weeks. What gives?" Either the rate or the capacity. Champions and a short video in each language can cut first-week tickets; if wave 1 shows 60 per 1,000 instead of 120, waves can double. Or the desk adds temporary staff. I'd show the sponsor that formula and let them pick, rather than promise a date the desk can't carry.

**Say this out loud:** "The model is about 2 cents a question, so it won't decide anything. Support will: new users file about 120 tickets per 1,000 in week one, the desk has room for 300 a week, so a wave is at most about 2,000 people. I'll measure the real rate on a small first wave and resize."

## Step 3: Map the data: policies per country, identity attributes, and what telemetry may hold

![AI system design interview step 3, data for an enterprise AI rollout drawn as a mail sorting office: an employee badge with country, language, site and employee group feeds a sorter that routes to six country pigeonholes of policy documents, each with a content owner, and a separate locked box for telemetry with counts only](images/05-step3.jpg)

The pilot had one knowledge base and no rules about who sees which policy. At 8,000 people, the data question is: which documents apply to this person, who keeps them current, and what may we record about them?

**Policies are per country.** Leave, overtime, benefits and expenses differ by country, sometimes by site or employee group. Each document gets a country, a group, a language and an owner, and every answer is filtered to the asker's country and group before retrieval, as on Recipe 2, never after. A French employee must never get the American parental leave policy, however similar the question.

**Languages are native, not translated.** Index each country's documents in the language they were written in, and let the model answer in the asker's language with a citation to the original. Machine-translating policy into the index creates a second, unofficial version nobody owns. Where a country has no document for a topic, the assistant says so and opens a ticket.

**Identity attributes.** Single sign-on supplies country, language, site and employee group. HR systems often have stale or missing values, and a wrong country sends someone the wrong policy silently, so count missing values per site before each wave.

**Content owners.** One HR and one IT owner per country, named, with a review date on every document. In the pilot the FDE kept content current; that ends at hand-over.

**Telemetry is data about employees.** Questions can reveal health, family or performance issues, and usage logs can look like monitoring. Decide with the customer's legal team and, where they exist, employee representatives what is kept: by default, counts per site and week for groups of at least 10 people, thumbs up or down, and the topic, not who asked what. Conversation text stays in its region, for a short time, for debugging only.

**Expect this follow-up:** "HR wants to see which managers' teams use it most. Do you build that?" Not in version one. A per-team usage view can be read as monitoring, which in several of these countries may need consultation with employee representatives before launch. I'd give HR site-level adoption, which answers the business question, and confirm any finer view with the customer's legal and works-council contacts first.

**Say this out loud:** "Every document carries a country, group, language and owner, and retrieval filters on the asker's attributes from single sign-on. Policies stay in their own language. Telemetry is counts per site, agreed with legal and employee representatives before launch, not a record of who asked what."

## Step 4: Draw the request path (the production architecture for six countries)

![AI system design interview step 4, production architecture diagram for an enterprise AI assistant rollout: employees sign in through single sign-on, a feature flag service checks their wave, a router sends them to a regional deployment per data region with its own assistant, index and logs, usage and outcome telemetry flows to a dashboard, a support desk escalates to the owning team, with a kill switch and a dashed rollback path](images/06-step4.jpg)

The assistant itself barely changes from the pilot. What gets drawn today is everything around it that lets 8,000 people use it, and lets someone else run it.

**Single sign-on.** Every request starts with the company's identity provider, which supplies the attributes from step 3. Kiosk users sign in with their badge or a short session that ends when they walk away; test this at a plant before wave 1, not after.

**Feature flags per wave.** A flag service decides who sees the assistant, by country, site and group. A wave is a flag change, not a deployment, so it can be paused or reversed in minutes. People not yet in a wave see the old help page.

**A deployment per data region.** Suppose the customer's legal team decides EU employees' conversations stay in an EU region, Japan's in Japan, and the Americas in a US region. Each region then runs its own copy: the assistant service, the model endpoint, the policy index for its countries, and its conversation logs. A router sends each user to their region from their country attribute.

**Telemetry.** Each region sends counts to one dashboard: active users per site, thumbs up and down, topics, tickets opened, answers with no source. That dashboard drives the wave gates in step 5.

**The support path.** A help link in the assistant opens a ticket in the existing IT service desk tool, tagged with the region and the answer's sources, never a separate inbox. The desk works from a runbook: login problems, wrong-country answers, a missing document, a complaint. What it can't solve goes to the owning team, and content problems go to that country's content owner.

**Kill switch and rollback.** One switch per region turns the assistant off and shows the old help page; the desk lead and the owning team's on-call can use it without a deployment. Every change (prompt, model version, index) ships as a new version behind the same flags, and rollback means pointing back to the last version: the dashed path.

**Expect this follow-up:** "Three regional copies triple your operations work. Why not one global deployment?" If legal allows one region, run one: it is simpler. But the decision is legal's, and once made, the copies must be identical, deployed from one pipeline with one configuration and one eval run per region. A model version may reach one region weeks after another, so a release waits for all three or is flagged by region.

**Say this out loud:** "Users sign in through single sign-on, a flag decides their wave, and a router sends them to their data region's own deployment. Telemetry is counts only, tickets go to the existing service desk with a runbook and an escalation path, and each region has a kill switch and one-step rollback."

## Step 5: Define the evals: adoption, outcomes and per-language quality

![AI system design interview step 5, evals for an enterprise AI rollout drawn as a stadium scoreboard with weekly active users, week-4 return rate, how-to tickets and per-language quality, and two counters at zero for wrong-country answers and names in telemetry](images/07-step5.jpg)

A pilot is judged on answer quality. A rollout is judged on four kinds of number, and each wave gate reads all of them.

**Quality, per language.** Each country's HR owner writes 200 real questions in their own language with the right answer and source document: 1,200 in all. Run them on every release, per region. The gate: no language more than 5 points below English on correct answers. Averages hide a language that fails.

**Adoption.** Weekly active users per site, and the week-4 return rate: of a wave's users, how many still use it four weeks after their first week. First-week usage is curiosity; week-4 return is value.

**Outcome.** The number agreed with the sponsor in step 1: how-to tickets to the HR and IT desks per 1,000 employees, compared with sites not yet live.

**Support.** First-week tickets per 1,000 new users per wave, against the 120 assumed in step 2, and time to resolve. Resize the next wave from the measured rate.

**Gates at zero.** No wrong-country answer: a deterministic check that every cited document's country and group match the asker's attributes, run on every answer and on the eval set. No personal names or employee IDs in telemetry: a scan of what leaves each region.

**Expect this follow-up:** "Usage dropped 40% in week three. Is the rollout failing?" Not necessarily: novelty fades in every launch. I'd look at week-4 return by site and at the outcome metric. If ticket volume is still falling at live sites, the people who stayed are getting value. If one site dropped to nothing, ask its champion: often it is a kiosk login problem or a missing local policy, not the model.

**Say this out loud:** "Each wave gate reads four things: quality per language with no language more than 5 points behind English, week-4 return, how-to tickets against sites not yet live, and first-week support load. Two gates sit at zero: wrong-country answers and personal data in telemetry."

## Step 6: Walk the failure modes: a ticket flood, the wrong country's policy, a quiet language

![AI system design interview step 6, failure modes of an enterprise AI rollout drawn as a fishing net with four holes being mended: ticket flood, wrong country's policy, a language nobody measured and stale content after hand-over, each with its fix](images/08-step6.jpg)

Most rollout failures are not outages. They are quiet: things that work for most people and fail for some, until those people stop using it.

**A ticket flood.** A wave files 200 tickets per 1,000 instead of 120. The gate holds the next wave, the desk works the runbook, and the top three causes are fixed before anyone else joins.

**The wrong country's policy.** An employee with a missing country attribute gets the default, HQ's, policy, and the answer sounds right. The fix is to fail closed: no country attribute, no policy answer, just a ticket and a line saying why. The zero-gate check catches the rest.

**A language nobody measured.** Japanese answers are fine in testing but cite English documents because the Japanese ones were scanned images with no text. Per-language evals catch it; the fix is in the content, not the model.

**Content goes stale after hand-over.** Six months later a leave policy changes and the assistant still quotes the old one. Every document has an owner and a review date; an expired document drops out of retrieval and its owner is alerted.

**Employee representatives object mid-rollout.** If a country's works council wasn't consulted, the rollout there can stop. Consult before wave 1, with the telemetry list from step 3 in writing.

**Expect this follow-up:** "An answer gave someone the wrong overtime rule and they acted on it. What happens?" Fix the cause first: find the document and attribute behind it, and add the case to that country's eval set. The assistant's citation shows exactly which document it used, which is why citations are not optional. Then check, with the customer's HR, that the answer screen says policy answers must be confirmed for decisions about pay.

**Say this out loud:** "The failures to design for are quiet ones: a ticket flood the gate catches, a wrong-country answer that fails closed, a language with no eval, and content that rots after hand-over. Each has an owner and an automatic check."

## Step 7: Plan the rollout and the hand-over to the customer's team

![AI system design interview step 7, rollout and hand-over of an enterprise AI assistant drawn as a relay race with five waves of 500, 1,500, 2,000, 2,000 and 2,000 users, a hurdle gate before each wave, a pause flag, and the baton handed to the customer's owning team at the finish](images/09-step7.jpg)

The rollout is a relay, not a sprint: every wave is a hand-off, and the last hand-off is to the customer's own team.

**Before wave 1.** Train the 160 champions, one per 50 employees, chosen by site managers, in their own language: what it does, what it doesn't, how to file a ticket. Consult employee representatives where required. Test kiosk sign-in at one plant. Write the runbook with the desk.

**Wave 1: 500 people.** The pilot users, the champions and one office and one plant in two countries, so both device types and two languages are tested. Its real ticket rate resizes everything after it.

**Waves 2 to 5.** 1,500, then 2,000, 2,000 and 2,000, two weeks apart, by country and site, so each wave lands on desks and champions who are ready. Ten weeks in all. Before each wave the gate reads step 5: tickets under capacity, no language behind, zero wrong-country answers, adoption holding at live sites. Any failure pauses the next wave, not the whole programme.

**The hand-over, planned from week one.** The owning team, the customer's own platform engineers and a product owner, joins at wave 1 and takes over in stages: first they shadow the FDE, then the FDE shadows them. Exit criteria: two weeks of on-call and escalations handled alone, one release shipped through the eval gate, one rollback drill, and a named content owner per country. The FDE's last weeks, 11 and 12 of the plan, are for that, not for features.

**Left out of version one.** Actions such as booking leave or resetting passwords, per-team usage views, and countries beyond the six.

**Expect this follow-up:** "Three weeks before you leave, the owning team says it isn't ready. What do you do?" Ask which exit criterion is missing and fix that one, not everything. If it is on-call skill, run more incidents in a drill. If the team was never staffed, that is the sponsor's problem to raise now, in writing, with the risk named: a system nobody owns degrades within months. I'd rather extend two weeks with a clear criterion than leave a system that only I can run.

**Say this out loud:** "Champions first, then five waves sized by support load, two weeks apart, each behind a gate that can pause the next one. The customer's owning team joins at wave 1 and takes over in stages, and I leave only when they've run on-call, a release and a rollback without me."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same assistant, same 8,000 people, but the German works council agrees only to counts for groups of at least 10 people, kept no more than 30 days. Plan the rollout."

The twist breaks this answer in one place: measurement. Check two things when you finish. How do you compute the week-4 return rate and the first-week ticket rate without per-person records (hint: count by wave and site, not by person)? And does the gate before each wave still work for a small site with fewer than 10 users?

## AI rollout FAQ

### Why do enterprise AI pilots fail to reach production?

Pilots run on friendly users, one language and an engineer on call, so they hide support load, content gaps and missing owners. The system often works; the organisation around it isn't ready to run it.

### How do you size rollout waves for an internal AI tool?

Estimate first-week support tickets per 1,000 new users from a comparable rollout, and divide the support capacity left after current users by it. Start small, measure the real rate, and resize the next waves.

### What metrics show an AI assistant rollout is working?

Adoption (weekly active users and week-4 return), an outcome agreed with the sponsor such as fewer how-to tickets, quality per language, and support load. Usage alone mostly measures curiosity.

### How do you roll out an AI assistant in several countries?

Filter answers to each country's own policies, index documents in their original language, run a deployment per data region if legal requires it, and evaluate every language separately. Confirm local rules on data and employee consultation with the customer's legal and works-council contacts.

### What are AI champions in a rollout?

Employees, about one per 50 users, trained before launch to help colleagues on their floor and report what fails at their site.

### How does an FDE hand over an AI system to the customer?

Bring the owning team in from the first wave, hand over in stages, and leave only against exit criteria: they have run on-call, shipped a release through the evals and done a rollback drill, and every content area has an owner.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 28](../../5-in-the-field/28-prompt-rag-finetune/README.md) · [Recipe 30 →](../../5-in-the-field/30-capstone-claims-agent/README.md)
