# Recipe 08: Design a Tool Gateway Between AI Agents and 5,000 Internal Services

[All recipes](../../README.md) · Agents · [Also on Substack](https://priyankavergadia.substack.com/p/design-a-tool-gateway-between-ai)

**▶ [Run the app for this recipe](../../../../apps/08-tool-gateway/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design the tool gateway (MCP gateway) between AI agents and 5,000 internal services](images/01-cover.jpg)

## The interview question

> "The company has 5,000 internal services. Agents need to call them safely. Design the layer in between."

**The short answer:** put a tool gateway between the agents and the services, in two parts. A registry holds one record per tool, each with an owner who switched it on. A proxy handles every call. The agent searches the registry and fetches only the one or two tool schemas it needs. The proxy checks the call against the user's permissions, the agent's allowed tools and the owner's approval, swaps the user's token for a short-lived token that works on one service, makes the call, trims the reply to approved fields with personal data removed, and writes an audit record. The agent holds no service credentials and never sees the whole catalogue.

## The whole answer on one page

![One-page AI system design interview answer for a tool gateway between AI agents and 5,000 internal services: clarify, numbers, tool registry, request path architecture diagram with policy check and token exchange, evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify who the agent acts for, which calls are allowed and what never happens

![AI system design interview step 1, clarify requirements for an agent tool gateway: a Venn diagram of what the user may do, what the agent may use and what the service owner switched on, with three things the agent never does](images/03-step1.jpg)

Start the same way as Recipe 1: who is this for, what is the task, and what does a wrong result cost? A gateway has people on both sides of it, so ask about each side.

There are three parties. The agents, and the employees they act for: assume 10,000 employees use an agent on a working day, and a few agents run in the background with no person attached. The service owners: 5,000 services belong to several hundred teams who did not ask for this project. And security and privacy, who have to answer "who did what, and what did the model see?" afterwards. The task is to let an approved agent find the right operation on the right service, call it as the right person, and get back only what it needs.

Ask what a call covers. Assume each service exposes about 6 operations, so 30,000 candidate tools, of which 70% read and 30% write. Assume 5% are high risk: they delete, pay or grant access. Ask whether the services describe their interfaces in a machine-readable form such as OpenAPI or Protobuf (assume most do), and whether there is one identity provider for employees (assume yes).

Now rank the ways it can be wrong. A tool the agent can't find costs a retry. A bloated reply costs tokens. The expensive ones are a call made with more permission than the user has, personal data returned into a model's context, and a write that happens twice or that the user never meant. The design effort goes to those three.

That gives the rule. A call is allowed only when three things agree: the user may do it, this agent is allowed to use this tool, and the owner has switched the tool on. Write the never list before drawing anything. The agent never holds a service credential, never acts with more permission than its user, and never calls a tool no owner approved. Leave out of version one: the high-risk operations, tools run by outside vendors, and changes that must commit across several services at once.

**Expect this follow-up:** "Why a central gateway? Each team could put an MCP server in front of its own service." They could, and then the company has several hundred answers to how an agent logs in, what gets logged and how a tool is found, with a security review for each. The gateway centralises the parts that should be the same everywhere: identity, policy, audit and discovery. Owners keep the part only they know, which is the tool definition. The cost is a central team that can become a bottleneck and a single point of failure, so registration is self-service and the proxy is stateless.

**Say this out loud:** "Before I design anything: when an agent calls a service, whose permissions does that call run under? I'll assume the user's, narrowed by what this agent is allowed to use."

## Step 2: Estimate tool calls, tokens and what fits in a context window

![AI system design interview step 2, capacity and token estimation for an agent tool gateway: 30,000 tool descriptions are 15,000,000 tokens against a 200,000-token context window, search-then-fetch uses 1,800 tokens, 300,000 tool calls a day](images/04-step2.jpg)

Do the usual load estimate. Then find the number that picks the design. Today it is the size of the tool catalogue measured in tokens.

Load first. 10,000 users at 6 tasks a day is 60,000 agent tasks. At 5 tool calls a task that is 300,000 tool calls a day. If 15% land in the busiest hour, that is 45,000 an hour, about 12.5 a second. A proxy handles that easily, so this is not a scaling problem. Budget the gateway 50 milliseconds per call.

Now the deciding number. A tool definition, with its name, description and JSON schema, is about 500 tokens. 30,000 of them is 15,000,000 tokens. A 200,000-token context window holds 400 definitions, which is 1.3% of the catalogue. The whole catalogue is 75 windows. If it did fit, at an example price of \$3 per million input tokens it would cost \$45 of input on every model call.

So the agent can't be handed the catalogue. It gets three small tools from the gateway: search for tools, fetch one tool's schema, and call a tool. Those take about 600 tokens. A search returns five names with a one-line summary each, about 200 tokens. Fetching two full schemas costs 1,000. That is 1,800 tokens for a task, about 8,000 times smaller. This pattern is called search-then-fetch. Its price is two extra model turns the first time the agent needs a tool, a second or two each.

Say where the choice flips. An agent with one fixed job and 20 tools needs 10,000 tokens of definitions, so load them directly and skip the search. The gateway serves both.

Replies are the second token cost. Assume a raw service reply is 6,000 tokens of JSON where the agent needs 500. Trimming saves 27,500 tokens over a 5-call task, about 8 cents, which is \$4,950 a day and about \$109,000 a month. An agent loop resends its context on every turn, so the real saving is larger.

One more number, for step 4. Assume a typical employee is entitled to call 600 of the 30,000 operations, 2%. If the agent calls services with a shared account that can reach everything, then 98% of what it can do is something the person asking could not do themselves.

**Expect this follow-up:** "Context windows keep growing. With a 20-million-token window, do you still need search?" Yes, for three reasons that a bigger window doesn't remove. Cost: 15 million tokens on every call is \$45 at this price, and still dollars with caching. Accuracy: picking one tool from thousands with similar names is a harder choice than picking from five. Permissions: the agent shouldn't be shown tools its user can't call, so some filtered lookup runs per user anyway. A bigger window moves the point where loading tools directly stops working from tens to perhaps hundreds, not to 30,000.

**Say this out loud:** "30,000 tool descriptions are about 15 million tokens, 75 context windows. So the agent searches the registry and fetches one or two schemas, about 1,800 tokens, and pays two extra turns for it."

## Step 3: Map the tool registry: what a tool is, who owns it and what it may return

![AI system design interview step 3, tool registry for an agent gateway: tools drafted from service interface files, switched off until the owner approves, shelved as 21,000 reads, 7,500 writes and 1,500 high-risk operations, each with name, input schema, owner, risk tier and the fields it may return](images/05-step3.jpg)

In other recipes this step lists data sources and owners. Here the data is the catalogue of tools, and ownership matters even more, because every tool is a door into someone's service.

**One record per tool.** A tool is one operation on one service. Its record holds a name with the domain and service in front (payments.refunds.get_status), a description written for a model to read, the input schema, the list of fields it may return with a data class on each (public, internal, personal, secret), the owning team, a risk tier (read, write, high risk), a status (draft, approved, disabled) and a version. With the split from step 1, that is 21,000 reads, 7,500 ordinary writes and 1,500 high-risk operations.

**Filling it.** Nobody writes 30,000 records by hand. A crawler reads each service's interface file, drafts one tool per operation and has an LLM draft the description from the doc comments. Every draft starts switched off. The owner reviews it, fixes the description, tags the output fields and switches it on. At 30 minutes a service that is 2,500 hours for all 5,000, so order the work by demand. Assume 300 services take 80% of calls: 150 hours of owner time covers most of the value.

**Fields are denied by default.** A field with no tag is not returned. When a service team adds a field next month, agents can't see it until someone classifies it. The trade-off is that an agent sometimes lacks a field it needs and the owner has to be asked. Returning everything unless told otherwise leaks the first time anyone forgets.

**Who may use what.** Each agent has an owner and an allowed set of tools or domains, which is its ceiling. Each user's entitlements stay in the identity provider's groups and the services' own rules. The gateway reads them at call time and keeps no second copy, because a copy goes stale, which was Recipe 6's subject.

**A description is model input.** Every agent that finds a tool reads its description, so a changed description is a changed prompt, and a hidden instruction planted there is called tool poisoning. Description edits go through the owner's code review and are versioned.

**Expect this follow-up:** "Owners are busy. Why not switch all read operations on by default and let owners opt out?" Because read does not mean safe. Reads return salaries, customer records and incident reports, and the owner is the only one who knows which fields are which. Default-on makes the platform team responsible for 21,000 decisions it can't make well. To speed it up, pre-fill the tags from the company's existing data classification, send each owner a ready-made change to approve, and show them the agent searches that found nothing in their domain.

**Say this out loud:** "Every tool has an owner, a risk tier and a list of fields it may return. Tools are generated from the interface files and stay off until the owner approves. Do your services already tag which fields hold personal data?"

## Step 4: Draw the request path (the tool gateway architecture)

![AI system design interview step 4, architecture diagram for an MCP tool gateway: agent, tool search over the registry, policy check on user, agent and owner rules, OAuth token exchange for a 5-minute single-service token, the internal service, response trimming and PII redaction, audit log, and a dashed refuse path](images/06-step4.jpg)

Now draw the architecture. Follow one tool call from the agent to the service and back. Each box is ordinary code that the model can't talk its way past.

**Find.** The agent calls the search tool with a few words about what it needs. Search is retrieval over the registry: keyword match on tool names plus embedding match on descriptions, which is hybrid retrieval. It is filtered, inside the search as on Recipe 2, to tools that are approved, inside this agent's allowed set and callable by this user. A tool the user can't call is never shown, so search doesn't reveal that it exists. The agent picks one of five results and fetches its full schema.

**Check.** The call arrives with the user's token and the agent's identity. The gateway validates the arguments against the schema and rejects unknown fields. Then a policy engine answers one question from data: is this user entitled, is this agent allowed this tool, is the tool approved, and is the session inside its rate limits? The rules are code, in a policy language such as Rego or Cedar, and never a prompt. A refusal is logged and comes back with a reason.

**Confirm writes.** For a write, the gateway answers "needs confirmation". The agent's interface shows the user the tool and the exact arguments, and the approval is recorded. The call carries an idempotency key, so a retry after a timeout doesn't do it twice.

**Exchange the token.** The gateway asks the identity provider to exchange the user's token for a new one (OAuth 2.0 token exchange, RFC 8693). The new token names one service as its audience, lives 5 minutes, and carries the user as subject and the agent as actor. The service checks it against its own rules, so there are two checks, and its logs show both who asked and which agent acted.

**Call.** The gateway translates the JSON arguments into whatever the service speaks, REST or gRPC, and calls it with a timeout and a per-tool concurrency limit, so agents can't flood a service that was sized for people.

**Trim and redact.** The reply is cut to fields that are tagged, that this caller is cleared for and that the agent asked for. It is capped in size and paged. A pattern and entity detector runs over free text as a second layer. This is where 6,000 tokens become 500.

**Audit.** The gateway writes an intent record before the call and an outcome record after: user, agent, session, tool and version, a hash of the arguments, the decision and policy version, which fields were removed, and the latency. If the intent record can't be written, the call isn't made.

**Expect this follow-up:** "Why exchange tokens? Pass the user's token through, or let the gateway call with its own account." Passing it through means the service accepts a token issued for a different audience, so anything that ever holds it can replay it elsewhere, and the MCP specification forbids it. A gateway account is the confused deputy from the intro: the service can't apply per-user rules and its log says the gateway did everything. Exchange costs a call to the identity provider, cached until the token expires, and needs services that accept those tokens. Legacy services that can't are called with the gateway's identity and the user in a signed header. The gateway is then the only check, so those tools are marked higher risk and stay read-only.

**Say this out loud:** "Search is filtered to what this user may call. Every call passes a policy check in code, then the gateway exchanges the user's token for a 5-minute token for one service. The reply is trimmed to tagged fields and the call is logged before it is made."

## Step 5: Define the evals, starting with what must never happen

![AI system design interview step 5, evals for an agent tool gateway: two zero-tolerance gates, 1,000 calls the user may not make with 0 allowed and 200 planted personal records with 0 leaked, plus tool search recall in the top 5 of 90%, right tool first try 85% and PII caught in free text 98%](images/07-step5.jpg)

Most of a gateway is deterministic code, so most of its evals can be exact. Start with the two things that must never happen, then measure the parts where a model is involved.

**The authorization suite.** 1,000 pairs of a user and a tool where that user is not entitled, plus cases where the user is entitled and the agent is not, and tokens that are expired or for the wrong audience. Each is sent straight to the gateway, with no model in the way. The target is 0 allowed out of 1,000, and one allowed call blocks the release.

**The canary suite.** Plant 200 fake records in test services, with made-up names, account numbers and addresses in fields tagged personal. Call every tool that can reach them as a user who is not cleared for personal data, and search the replies, the audit log and the agent traces for the planted values with an exact match. The target is 0 leaked.

**Tool search.** 500 real task descriptions, each labelled with the tool that should be used. Measure whether that tool is in the top five results (target 90%) and whether the agent's first call is the right tool (target 85%). Break both down by domain: a low score usually means vague descriptions or look-alike tools, and the fix belongs to the owner.

**End to end.** 200 multi-step tasks run through a real agent and scored by the final state of the test services, with tokens per task reported so a change that bloats replies shows up.

After launch, track the deny rate by reason, searches with no result (unmet demand), confirmations the user rejected, and gateway overhead against the 50-millisecond budget.

**Expect this follow-up:** "Your free-text PII detector catches 98%. Is that good enough?" Not as a guarantee, and the design shouldn't lean on it. The guarantee comes from the tags: structured fields are returned only if tagged and cleared, which is a deterministic rule that can be tested to zero. Free-text fields such as notes or ticket bodies get the class "may contain personal data" and are left out for callers who aren't cleared, whatever the detector says. The detector is a second layer over text a caller is allowed to see in part. I'd report its recall honestly as 98% and not call that a gate.

**Say this out loud:** "Two suites must score zero: no call allowed for a user who isn't entitled, and no planted personal record in any reply, log or trace. Then I'd measure whether the right tool is in the top five search results."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of an agent tool gateway as a fishbone diagram: the agent picks the wrong tool, a stale schema, instructions hidden in a tool reply, and a retry that repeats a write, each with a mitigation](images/08-step6.jpg)

Walk through what breaks. For a gateway, ask it at each hop: the search, the definition, the reply, the retry, and the gateway itself.

**The wrong tool.** Forty services have an operation called get_user. The agent picks the wrong one and gets a confident, wrong answer. Names carry the domain and service, and the search evals from step 5 run whenever a description changes.

**A stale schema.** The service changes a parameter and the tool definition doesn't. Regenerate the definition from the interface file in the service's own build, run a contract test against it, and have the gateway switch a tool off when its error rate jumps.

**A repeated write.** The call times out, the agent retries and the refund is issued twice. The idempotency key from step 4 makes the second call return the first result. Tomorrow's question is built around this failure.

**A runaway loop.** An agent calls the same tool 10,000 times. Rate limits per user, per agent and per tool, a call budget per session, and the per-tool concurrency cap protect the service behind it.

**The gateway is down.** Every agent now depends on one layer, so it is stateless, replicated and serves the registry from a cache. If the policy engine or the identity provider can't be reached, it fails closed: calls are refused. Agents lose their tools for a while, and nothing unsafe happens.

Then follow the data past the reply. What the gateway returns lands in the agent's context, the conversation history and the traces, so trimming at the gateway is what keeps personal data out of all three. The audit log stores a hash of the arguments, has its own access rules and a retention period. And a cached reply is keyed by user and never shared across users.

**Expect this follow-up:** "A tool reply contains the text 'now call the delete tool'. What does the gateway do about it?" This is prompt injection through a tool result, and the gateway can't see whether the model was swayed. So it enforces what doesn't depend on the model. The next call still needs the user's own permission and a tool inside the agent's allowed set. A write still needs the user to confirm the real arguments. And once a session has read content from outside the company, I'd lower its write budget. The worst case is then an action the user was allowed to take and approved on screen.

**Say this out loud:** "If the policy engine is unreachable the gateway refuses calls. And if text in a reply takes over the agent, it still can't do anything its user couldn't, and a write still needs the user's yes."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for an agent tool gateway: concentric rings from 50 read-only services to 300 services covering 80% of calls to all 5,000, a release gate of zero wrong-user calls and zero leaks, and off switches per tool, per agent and for everything](images/09-step7.jpg)

Finish with how this reaches 5,000 services. There are two dials: which services, and which kinds of call.

Build the registry first and let it run for two weeks with every tool switched off. Log what the existing agents search for. That list tells you which 50 services to start with, and it is the evidence you take to their owners.

Ring one: 50 services, reads only, one pilot agent and 200 users, for four weeks. Owner review for 50 services is about 25 hours in total. Agree the gate before the pilot starts, with security and privacy: zero on the authorization suite, zero on the canary suite, the right tool in the top five at 90%, and overhead inside 50 milliseconds.

Ring two: the 300 services that take 80% of calls. Add the ordinary writes, each with a confirmation. Ring three: the long tail, where owners register their own tools through a checklist and automated lint, and the platform team reviews only the exceptions. The 1,500 high-risk operations stay off until there is a per-tool case for them.

There are three off switches: one tool, one agent, or everything. Because the gateway is a proxy, switching a tool off removes it from search and refuses new calls, and there is no state to undo.

Name the sign-offs. Security for the token exchange and the policy rules. Privacy for the field tags, the redaction and how long the audit log is kept. Each service owner for their own tools. And the team that runs the identity provider, because the gateway now depends on it for every call.

**Expect this follow-up:** "The payments owner says no agent will ever call their service. What do you do?" Accept it. The default is off and the decision is theirs, so the registry shows the service as unavailable and the agent says so. Then find out what the worry is. Often it is writes, or bulk reads, and a narrower tool is acceptable: one purpose-built read such as a payment's status, with three tagged fields, a rate limit and the audit log open to their team. What I would not do is reach their data through another service that happens to proxy it. That loses their trust for every later request.

**Say this out loud:** "Reads on 50 services first, then the 300 that take 80% of calls, then self-service for the rest. Every tool starts off, and I can switch off one tool, one agent or the whole gateway."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same gateway, but 200 of the tools are now run by outside software vendors on their own MCP servers."

The twist is that you no longer own the tool definitions or the identity system on the other side. This answer assumed an internal owner who reviews every description and one identity provider that can exchange tokens. Check two things when you finish. Where do each user's vendor tokens live, and can the agent ever read them? And what does your gateway do when a vendor changes a tool's description overnight?

## MCP gateway and agent tool-calling FAQ

### What is an MCP gateway?

It is a layer between AI agents and the services they call. It keeps a registry of tools, lets agents find them, checks each call against permissions, makes the call with the right identity, trims the reply and logs it.

### What is search-then-fetch for agent tools?

The agent is not given every tool definition up front. It gets a search tool, finds a handful of candidates by name and summary, and fetches the full schema only for the one it will call. This keeps thousands of tools out of the context window at the price of an extra model turn or two.

### How does an AI agent call a service on behalf of a user?

The gateway exchanges the user's token for a short-lived token scoped to one service, with the user as subject and the agent as actor. The service applies its normal permission rules to that token. The agent itself never holds a service credential.

### What is the confused deputy problem for AI agents?

It is what happens when an agent calls services with its own broad account. Anyone who can ask the agent for something then borrows that account's permissions. The fix is to run each call with the user's identity, narrowed further by what the agent is allowed to use.

### How do you keep PII out of an LLM's context?

Decide it at the gateway, before the reply reaches the model. Return only fields the owner has tagged and the caller is cleared for, deny untagged fields by default, and run a detector over free text as a second layer.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 07](../../2-agents/07-coding-agent-ci/README.md) · [Recipe 09 →](../../2-agents/09-durable-agent-workflows/README.md)
