# Recipe 13: Design One LLM Gateway for 40 Teams and 3 Model Providers

[All recipes](../../README.md) · Serving, latency and cost · [Also on Substack](https://priyankavergadia.substack.com/p/design-one-llm-gateway-for-40-teams)

**▶ [Run the app for this recipe](../../../../apps/13-llm-gateway/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design one LLM gateway for forty teams that call three model providers with their own API keys](images/01-cover.jpg)

## The interview question

> "Forty teams call three model providers with their own keys. Design one gateway for all of them."

**The short answer:** put one LLM gateway between the forty teams and the three providers, split into a control plane and a data plane. Teams get virtual keys, and the provider keys live only in the gateway. Each request passes a key check, a per-team token limit and budget, and a router that picks a healthy provider and falls back to a model the team has tested. Usage records and redacted logs are written after the reply, off the request path. The data plane is stateless and keeps serving from memory when the config database, the counter store or the log pipeline is down.

## The whole answer on one page

![One-page AI system design interview answer for an LLM gateway serving 40 teams and 3 model providers: clarify, numbers, virtual keys and provider keys, request path architecture diagram with rate limits, router and fallback, evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify who calls the gateway, what it must protect and what never happens

![AI system design interview step 1, clarify requirements for an LLM gateway: before, forty teams with up to 120 provider API keys calling three model providers directly; after, one gateway in between, with three things it must never do](images/03-step1.jpg)

Start the same way as Recipe 1: who is this for, what is the task, and what does a wrong result cost? A gateway is a platform, so the users are other engineering teams, and three more groups care about what it reports.

There are four parties. The forty product teams, who have working code and did not ask for a new hop. The platform team that will run the gateway. Finance, who can't say what each team spends. And security, who know that up to 120 provider keys (40 teams, 3 providers) sit in environment files, CI settings and notebooks, and that rotating a leaked one means finding every copy.

Ask what the traffic looks like. Assume three tiers by tokens: 30% is customer-facing and interactive (tier 1), 40% is internal and interactive (tier 2), and 30% is batch work such as evals and backfills (tier 3). Ask whether any team's data may go to only one provider or one region. Assume a few.

Now rank the ways it can be wrong. A batch job slowed by a limit costs minutes. The expensive ones are a gateway outage that takes forty teams down at once, a leaked provider key, one team starving another, and a reply that silently came from a model the team never tested.

Write the never list before drawing anything. The gateway never returns a provider key to a caller. It never lets one team's traffic throttle another's. It never moves a team to a model that team hasn't approved. It never holds up a reply to write a log. Leave out of version one: response caching and cost tuning (later this week), content guardrails, and self-hosted models (tomorrow).

**Expect this follow-up:** "Why a gateway at all? Give every team a shared client library." A library gives one API shape and nothing that needs enforcing. The keys are still on every laptop, a rate limit inside one process can't divide a company-wide quota, and an upgrade is forty deploys. A gateway holds the keys, sees all the traffic and changes in one place. Its cost is a network hop and shared fate, which the rest of this answer pays down.

**Say this out loud:** "Before I design anything: how much of this traffic is customer-facing, and may every team's data go to all three providers? I'll assume 30% is customer-facing and a few teams are restricted."

## Step 2: Estimate load, tokens per minute, cost and the gateway's downtime budget

![AI system design interview step 2, capacity and availability estimation for an LLM gateway: 2,000,000 requests a day, 11.3 million tokens a minute, $900,000 a month, two providers with fallback down 1 minute a month against 43 minutes for a 99.9% gateway](images/04-step2.jpg)

Do the usual load estimate. Then find the number that picks the design. Today it is minutes of downtime a month.

Load first. Assume 2,000,000 requests a day, each with 3,000 input tokens and 400 output tokens. If 10% land in the busiest hour, that is about 56 a second, with peaks near 111. At 8 seconds a request, about 900 streams are open at once. A few small proxies carry that, so this is not a throughput problem.

Tokens and money. The busy hour is 680 million tokens, which is 11.3 million tokens per minute (TPM). Providers set rate limits in TPM, so that is the unit of capacity. At example prices of \$3 per million input tokens and \$15 per million output tokens, a request costs 1.5 cents. That is \$30,000 a day and \$900,000 a month.

Now the deciding number. Assume each provider is down or returning errors 0.5% of the time, which is 216 minutes of a 30-day month. If a request can fall back to a second provider and the two fail independently, both are down 0.0025% of the time: about 1 minute a month. A gateway at 99.9% is down 43 minutes. So once fallback works, the gateway is 98% of the downtime that is left, and it is the same 43 minutes for all forty teams. The target has to be 99.99%, about 4 minutes.

That target decides the request path. Count what a request waits on. If each one makes a call to a counter store at 99.95%, a config database at 99.95% and a log store at 99.9%, those three multiply to 99.8%, which is 86 minutes a month before the gateway has a bug of its own. So the request path may wait on memory and on the model, and nothing else. Config is a copy held in memory, counters are local and synced in the background, and logs go to a queue.

The assumption: providers share clouds and regions, so they are not fully independent, and fallback only helps requests that can move. Both push the 1 minute up. The conclusion holds while the providers together are more reliable than the gateway.

A second number, for step 4. Assume traffic splits 60 / 30 / 10 across providers A, B and C: 6.8M, 3.4M and 1.13M TPM at peak, against limits of 9M, 5M and 2M. If A fails, B and C have 2.47M TPM spare between them, which is 36% of A's traffic. Tier 1 is 30% of A's traffic, 2.04M, so it fits and the rest does not.

And one for budgets. A job stuck in a loop at 50 requests a second spends \$2,700 an hour, \$162,000 over a weekend. A spend counter that runs 60 seconds behind lets \$45 through, so budgets can be enforced from a slightly stale counter.

**Expect this follow-up:** "Why not get enough quota on B to carry all of A's traffic?" Ask for it, because on pay-as-you-go a higher limit is often free. But a limit is not a reservation: a cold burst of 6.8M TPM can still be refused, and guaranteed capacity (provisioned throughput) is paid for whether it is used or not. And prompts tuned on A's model have not all been tested on B's. So I'd raise B's limit as far as it is free, pay for standby only for tier 1, and test it monthly with real traffic.

**Say this out loud:** "With fallback, two providers are down together about a minute a month, and a 99.9% gateway is down 43. So the gateway needs 99.99%, and its request path can't wait on a database, a counter store or a log write."

## Step 3: Map the data: virtual keys, provider keys, routes, prices and usage

![AI system design interview step 3, data model for an LLM gateway: virtual API keys per app with team, allowed models, tokens per minute, monthly budget and log policy, three provider keys held in a vault, and usage events for cost tracking](images/05-step3.jpg)

A gateway stores little, and each record has a different owner. List the records, who owns each, and where it lives while a request is being served.

**Virtual keys.** A team never holds a provider key again. Each app and environment gets a key the gateway issued, so a leak revokes one app and not a team. The gateway stores only a hash. The record carries the team, app and tier, the model aliases it may call, a TPM limit, a monthly budget, the log policy, and any data rule such as "provider A, EU region only".

**Provider keys.** These live in a secrets manager and are loaded into the gateway's memory. Rotation now happens in 3 places and not 120. Several keys in one provider account usually share one rate limit, so adding keys does not add quota.

**Routes.** Apps call an alias such as chat-large. The route table maps it to an ordered list of targets: provider, pinned model version, region. The team that uses an alias approves its fallback target, because the fallback is a different model and their output parser may not survive it.

**Prices.** One dated row per model. Cost is computed when the usage record is written, so a later price change doesn't rewrite history.

**Usage and logs.** Every request leaves one usage record of about 1 KB: team, app, alias, the model that served it, tokens, cost, time to first token, status, and whether it fell back. That is 2 GB a day. Prompt and reply bodies are 13.6 KB each, 27 GB a day and 816 GB over 30 days, and they would be the most sensitive store in the company: every prompt from every team in one place. So bodies are off by default. A team opts in per app, the text is redacted before it is stored and kept 30 days, and only that team can read it.

**Two planes.** All of this is written in the control plane: a database and an admin API. Each proxy in the data plane holds a full copy in memory and keeps its last good copy if the control plane disappears. During that outage no new key can be issued, and existing traffic doesn't notice.

**Expect this follow-up:** "Finance wants a hard budget cap per team. Do you enforce it?" It depends on the tier, so the cap is a policy on the key. Batch and development keys stop at 100%. A customer-facing key gets alerts at 50%, 80% and 100% and a page to its owner, because a hard stop there turns an accounting problem into a customer outage. Its spend is bounded another way: the TPM limit caps dollars per hour, and an alert fires when the spend rate is five times last week's. Finance and the product owner sign that policy per tier before launch.

**Say this out loud:** "Teams hold virtual keys with a limit, a budget and a log policy. The three provider keys stay in the gateway. Every proxy serves from a copy of the config in memory. Who decides what happens when a team hits its budget?"

## Step 4: Draw the request path (the LLM gateway architecture)

![AI system design interview step 4, architecture diagram for an LLM gateway: team app, virtual key check, token rate limits and budget, a router with provider health checks, provider A as first choice and a dashed fallback path to provider B, config held in memory, counters synced in the background and a usage log written after the reply](images/06-step4.jpg)

Now draw the architecture. Follow one request from an app to a provider and back, and at each box ask what it waits on.

**Check the key.** Hash the key the app presented and look it up in memory. There is no network call. A known key attaches the team, app and tier to the request.

**Limit.** Limits are token buckets counted in tokens, per key and per team. Before the call, the gateway reserves the estimated input tokens plus the request's max output tokens. After the reply it corrects the bucket with real usage. Each proxy keeps local buckets and syncs them with a shared store about once a second. If the store is unreachable, each proxy enforces its share of the limit. That allows a small overshoot, the price of having no store on the request path. Over the limit, that team gets a 429 with a Retry-After header, and nobody else does. Batch keys may only use capacity that is spare.

**Route.** Resolve the alias to its target list. Skip any target whose circuit breaker is open (its error or timeout rate over the last 30 seconds crossed a threshold) or whose provider quota has no room, and take the first one left. Keep requests with the same prompt prefix on the same target, so the provider's prompt cache keeps hitting.

**Translate and stream.** Apps send one request shape, and an adapter per provider translates it. A team that needs one provider's full API gets a native pass-through route, which keeps the keys, limits and logs and gives up cross-provider fallback. Chunks are forwarded as they arrive, and the budget for added time to first token is 20 milliseconds.

**Retry and fall back.** Only before the first byte has gone to the caller. A 429, a 5xx or a first-token timeout gets one retry on the next target. A 400 (bad request, context too long, content filter) is never retried, because it would fail the same way anywhere. Retries are capped at 10% of a target's requests, so the gateway can't multiply an outage. Once the stream has started, a failure goes to the caller as an error event.

**Meter and log.** Token counts come from the usage field the provider sends at the end of the stream. The gateway puts a usage record on an in-memory queue. A pipeline off the request path redacts bodies (pattern detectors for keys, tokens, card numbers and emails) before anything is stored. If the queue fills, bodies are dropped first and counts are kept. A response header names the model that served the request.

**Expect this follow-up:** "Why redact only the logs? Redact the prompt before it reaches the provider." That is a different feature. In-line redaction sits on the request path and changes the prompt: the model sees a placeholder where the email was, and the answer gets worse unless you map the values back. Some teams need it by contract, so I'd offer it per key, as a library inside the proxy, failing closed for those keys only. The default is to redact what is stored, because a log lives for 30 days and people read it.

**Say this out loud:** "Key check and limits run from memory. The router skips providers whose breaker is open and falls back only before the first byte and only to a model the team approved. Usage and logs are written after the reply, from a queue."

## Step 5: Define the evals, starting with what must never happen

![AI system design interview step 5, evals for an LLM gateway: zero planted secrets in logs and zero cross-team reads, plus four failure drills: provider A blocked, counter store stopped, control plane stopped and log pipeline stalled](images/07-step5.jpg)

A gateway writes no text, so most of its evals are exact tests and drills. Model quality belongs to the teams, with one exception: the fallback.

**Two gates at zero.** Secrets: send 500 planted secrets (strings shaped like API keys and card numbers) in prompts with body logging on, then search the stored logs, traces and error messages by exact match. Zero found. The same search runs for the real provider keys in every response. Isolation: 200 attempts to use team A's key to read team B's logs or usage, or to call B's alias. Zero succeed.

**Pull-the-plug drills.** Weekly in staging, monthly in production. Block provider A: tier 1 success is back above 99% within 30 seconds and batch waits. Stop the counter store: requests continue and limits go local. Stop the control plane: traffic continues on the last good config. Stall the log pipeline: replies are unaffected, bodies are dropped and counts are kept.

**Fairness.** One team sends at ten times its limit for ten minutes. The other teams' error rate and time to first token must not move.

**Accounting.** Each month the gateway's cost per provider is compared with the invoice. The target is within 1%, \$9,000 on \$900,000. A larger gap means a wrong price table or traffic going around the gateway.

**Fallback quality.** Before a fallback target is switched on for a team, that team's golden set runs against it, and it is enabled only inside the team's threshold, say two points below the primary. Overhead is tracked always: p99 added time to first token under 20 milliseconds.

**Expect this follow-up:** "Provider A hasn't failed in months. How do you know failover works?" You don't, unless you make it fail. Once a month, in working hours, mark A unhealthy for one tier 1 alias for 15 minutes and watch the success rate, B's quota and the team's quality metrics. An untested fallback rots: quotas shrink, model versions retire and prompts drift. The cost is 15 minutes on the second-choice model, on a schedule the team agreed.

**Say this out loud:** "Two tests must score zero: no planted secret in any log, and no team reading another's data. Then I'd pull four plugs on a schedule (a provider, the counter store, the control plane, the log pipeline) and show that replies keep flowing."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of an LLM gateway drawn as falling dominoes: retry storm, noisy neighbour, bad config push and fallback overload, each with its mitigation](images/08-step6.jpg)

Walk through what breaks. A shared layer has one failure pattern: a problem that used to hurt one team now spreads to forty. Name what stops each one.

**Retry storm.** A provider slows down. The app's SDK tries three times and the gateway tries three times, so one request becomes nine. The 10% retry cap and the circuit breaker stop the gateway's part.

**Noisy neighbour.** A team starts an eval job: 5,000 requests of 4,000 tokens, 20 million tokens sent at once. Provider A has 2.2M TPM spare at peak. Without per-team buckets, the job takes all of it for nine minutes and every other team sees 429s. With a 500,000 TPM batch limit it runs for 40 minutes and nobody notices.

**Fallback overload.** A fails and 6.8M TPM arrives at 2.47M of spare capacity. B starts refusing everyone, including the teams that were on B already. So B's own traffic is admitted first, then tier 1 from A, and the rest waits or gets a clear error.

**Bad config push.** A wrong route or limit reaches every proxy in seconds, which makes it the quickest way to take forty teams down. Validate each change, apply it to one proxy and one team first, widen in stages, and keep the previous version one click away.

Then follow the data. Keep bodies out of trace spans, or tracing becomes a second copy. Provider error messages can echo a prompt, so they get the same redaction. And when a caller disconnects mid-stream, cancel the upstream request, or the tokens are still billed.

**Expect this follow-up:** "The whole gateway is down. What do forty teams do?" Make that unlikely, then leave a way out. Run two independent cells in different regions, released at different times, each sized for the full load, which at 900 streams is cheap. Clients know both endpoints. For tier 1 apps there is a break-glass key: a direct provider key sealed in the secrets manager. Reading it pages the platform team, and it is rotated afterwards. Every bypass key is a key outside the gateway again, so only tier 1 gets one.

**Say this out loud:** "Retries are capped so a slow provider doesn't become a storm. Limits are per team, so one batch job can't starve the rest. Config rolls out in stages. And if the gateway itself fails, there is a second cell and a sealed break-glass key for tier 1."

## Step 7: Plan the rollout

![AI system design interview step 7, migration and rollout plan for an LLM gateway: a board of 40 teams moving in three waves of 3, 12 and 25, a release gate, a per-team roll-back switch and old provider keys revoked at the end](images/09-step7.jpg)

This rollout is a migration. Forty teams have code that works today, and the plan has to give each of them a reason to move and a way back.

Start in pass-through mode. A team points its base URL at the gateway and keeps sending its own provider key, which the gateway forwards. Nothing else changes. The gateway measures, and within two weeks finance has its first cost report per team.

Wave one: 3 volunteer teams with internal tools move to virtual keys, and the gateway holds the provider keys. Limits run in observe mode first: the gateway logs what it would have throttled and enforces nothing. Set the limits from that data, then enforce.

Agree the gate before customer-facing traffic moves: both zero tests pass, two production drills have passed, p99 overhead has stayed under 20 milliseconds for four weeks, and the cost report is within 1% of the invoice.

Wave two: 12 teams with batch and internal traffic. Wave three: the last 25, customer-facing included. Fallback is switched on one alias at a time, after that team's golden set passes on the fallback model.

Finish by revoking the old provider keys, team by team, and blocking outbound traffic to the providers from everywhere except the gateway. Until the old keys are gone the migration isn't done. Roll-back is one setting per team, back to the provider's URL and the old key, which is why old keys are revoked two weeks after a team moves and not on the day.

Name the sign-offs. Security for key custody, redaction and log retention. Finance for budgets and prices. Each team's owner for its tier and fallback targets. Legal for which provider may see which data.

**Expect this follow-up:** "One team refuses to move. They say the gateway adds risk. What do you do?" Take it seriously, because they are right that it is a new dependency. Show them the measured overhead and the drill results, offer the native pass-through route, and point out what they gain: 216 minutes a month of provider downtime becomes about 5 with fallback. If the answer is still no, the decision belongs to security, not the platform team. The outcome is an exception with an owner and an end date, their key in the secrets manager, and their spend imported from the invoice.

**Say this out loud:** "Pass-through first, so teams change one URL and finance gets a report. Then three teams, twelve, and the last twenty-five, with limits in observe mode before they are enforced. It is finished when the old keys are revoked."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same gateway, but twelve of the forty teams handle EU customer data that may only be processed in the EU, by one approved provider."

The twist is that today's fallback assumed a request can go to any provider. For these twelve teams it can't. Check two things when you finish. What does your gateway do for those teams when their one provider is down, and does anything in your design route them elsewhere without saying so? And where do the proxies, the usage records and the logs for those requests run and live?

## LLM gateway FAQ

### What is an LLM gateway?

It is a proxy between applications and model providers. It holds the provider keys, gives each app its own virtual key, enforces rate limits and budgets, routes and falls back between providers, and records usage and cost.

### How is an LLM gateway different from an API gateway?

An API gateway counts requests that last milliseconds. An LLM gateway meters tokens, streams replies that last many seconds, translates between provider APIs and tracks cost per request.

### How does fallback between LLM providers work?

Each model alias has an ordered list of targets. A circuit breaker marks a target unhealthy when its error or timeout rate rises, and the router sends new requests to the next one. It needs a fallback model the team has tested and spare quota on the second provider.

### How do you rate limit LLM usage per team?

With a token bucket per team counted in tokens per minute. The gateway reserves the estimated input plus the maximum output before the call and corrects the count with real usage afterwards.

### What is a virtual key?

A key the gateway issues to an app in place of a provider key. It carries the team, the allowed models, a rate limit and a budget, and it can be revoked without touching the provider key behind it.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 12](../../2-agents/12-refund-approvals-undo/README.md) · [Recipe 14 →](../../3-serving-and-cost/14-gpu-fleet-sizing/README.md)
