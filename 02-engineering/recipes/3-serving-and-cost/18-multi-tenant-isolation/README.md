# Recipe 18: Add AI to a SaaS Product Without Leaking Data Between 10,000 Customers

[All recipes](../../README.md) · Serving, latency and cost · [Also on Substack](https://priyankavergadia.substack.com/p/add-ai-to-a-saas-product-without)

**▶ [Run the app for this recipe](../../../../apps/18-multi-tenant-isolation/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design multi-tenant isolation for an LLM feature in a SaaS product with 10,000 business customers, with tenant-scoped indexes, caches, logs and model settings](images/01-cover.jpg)

## The interview question

> "You're adding an AI feature to a SaaS product with 10,000 business customers. Design it so one customer's data never reaches another."

**The short answer:** make the tenant a fact of the request, not a parameter someone has to remember. Take the tenant ID only from the signed session token, and reach every store through a handle that is already scoped to that tenant, so a forgotten filter returns nothing instead of someone else's data. Then check again, independently: every retrieved chunk carries its tenant ID and code compares it with the token before the prompt is built. Share only what holds no customer bytes (base model, code, system prompt), keep everything derived from customer data per tenant, cap each tenant's share of capacity, and run canary tenants that try to read each other all day.

## The whole answer on one page

![One-page AI system design interview answer for multi-tenant isolation in an LLM SaaS feature: clarify the tenants and what must never cross, the leak-rate numbers, what is shared and what is per tenant, the request path architecture with a tenant check, canary tenant evals, failure modes and a staged rollout](images/02-onepage.jpg)

## Step 1: Clarify who the tenants are and what must never cross

![AI system design interview step 1, clarify requirements for a multi-tenant AI feature: 10,000 business customers from 40 users to 50,000, an assistant over each workspace, and the rule that no tenant data crosses between customers](images/03-step1.jpg)

Start as on Recipe 1: who uses it, what does it do, and what does a mistake cost? Then pin down what "customer" and "data" mean, because both are wider than they look.

The feature is an assistant inside each customer's workspace: it answers questions over that workspace's documents and tickets and writes summaries. The tenant is the company. Assume the sizes are very uneven: the median customer has 40 users, the largest has 50,000, and the top 100 customers hold half of all content.

Ask what counts as data. Not only the documents. Everything derived from them is the customer's too: chunks, embeddings, summaries, cached answers, conversation history, prompts in logs, thumbs-down feedback, eval examples built from their traffic, and any model weights trained on them. If it was computed from a customer's bytes, it belongs to that customer.

Ask what the contracts already promise. Enterprise SaaS contracts usually say customer data isn't used to train models for other customers, is deleted within a set time after the contract ends, and stays in a stated region. Those promises are requirements; write them down.

Then the never list: never put one tenant's bytes in another tenant's prompt, answer, cache hit or model; never let a request choose its own tenant; never fail open, so when the tenant is unknown the answer is an error.

**Expect this follow-up:** "Why not just tell the model, in the system prompt, to use only this customer's data?" Because the model can only leak what is already in its context, and an instruction can't take something out of the context. Isolation is decided by what reaches the prompt, so it lives in code before the prompt is built. I'd keep the line in the prompt and count it as zero layers of protection.

**Say this out loud:** "The tenant is the company, and tenant data includes everything derived from it: embeddings, caches, logs, feedback and fine-tunes. Can I see what the contracts promise about training, deletion and region?"

## Step 2: Estimate load, cost and what "never" means at this scale

![AI system design interview step 2, estimation for multi-tenant AI isolation: 2 million requests a day touching 8 tenant-scoped stores is 16 million scoped reads, a one-in-a-million miss rate gives 16 cross-tenant leaks a day, and two independent checks reduce it to about one in 174 years](images/04-step2.jpg)

Load and cost first, quickly. Then the number that decides this design, which is a probability.

**Load and cost.** Assume 2 million assistant requests a day, 200 per customer on average: 23 a second on average and about 93 at a 4x business-hours peak. At 3,000 input and 300 output tokens per request and example prices of \$1 and \$5 per million tokens, a request costs 0.45 cents: \$9,000 a day, \$270,000 a month, \$27 per customer per month on average.

**The deciding number.** Count the places one request touches tenant data: the tenant context, its settings, the index, the document store, the response cache, conversation history, logs and feedback. That is 8 scoped reads or writes, so 16 million a day and 480 million a month. Now suppose each scoped access is right 999,999 times in a million, because isolation depends on each developer adding a filter. That is 16 cross-tenant leaks a day, 480 a month. Being careful is not enough, because one slip in a million still happens every day at this volume.

**What that decides.** First, the filter can't be something you remember: the tenant is bound once from the token, and stores are reached only through handles already scoped to it. Second, add a second check that doesn't share the first one's failure: compare the tenant ID on every retrieved item with the token's tenant before the prompt is built. If each layer misses one time in a million and they fail independently, a leak needs both to miss: 480 million times one in a trillion is 0.00048 a month, about one in 174 years.

The assumption to say aloud is independence. Two checks that read the tenant ID from the same wrong place fail together and count as one. So the post-check takes the tenant from the token, never from the retriever's own arguments.

**Expect this follow-up:** "Where does one in a million come from?" Nowhere precise, and I'd say so. The point is the shape of the arithmetic: any per-access error rate times 16 million a day is a daily event unless the rate is near zero by construction. If the real rate were one in 100,000, one layer would leak 160 times a day and two would still be once in about 1.7 years, which is why I'd add the third layer in step 5: canaries that catch a broken layer quickly.

**Say this out loud:** "16 million tenant-scoped reads a day means a one-in-a-million slip is 16 leaks a day. So isolation is built into the handles, and a second, independent check sits right before the prompt."

## Step 3: Decide what is shared and what is kept per tenant

![AI system design interview step 3, data design for multi-tenant isolation: shared base model, code, system prompt, embedding model and GPUs on one side, and per-tenant chunks and embeddings, caches, conversation history, logs, fine-tuned adapters and eval sets on the other](images/05-step3.jpg)

One rule sorts every store: if it holds no bytes derived from a customer, it can be shared. If it does, it is that tenant's, and its key, path or partition says so.

**Safe to share.** The base model weights, the application code, the system prompt, the embedding model, the GPUs and servers, and metrics that hold counts but no content. A provider's prefix cache over our own static system prompt is fine too: that prefix is the same for everyone and holds nothing of theirs.

**Never shared.** Chunks and embeddings (an embedding is not anonymous: published inversion attacks reconstruct much of the original text from it). Response and semantic caches. Conversation history, keyed by tenant and user. Logs and traces with prompt text. Feedback and eval examples built from their traffic. And any fine-tuned weights, because a model can repeat what it was trained on.

**Index per tenant, or one index with a tenant key?** The skew answers it. The top 100 tenants hold 150 million chunks, 1.5 million each on average. The other 9,900 average about 15,000, and the median holds 3,000. A dedicated index for all 10,000 is wasteful: if every index has a floor of \$50 a month, that is \$500,000 a month before storing anything. One shared index with a tenant filter is cheap but fragile: one equal-sized tenant is 0.01% of it, and as Recipe 2 showed, filtering after a top-50 search would leave almost nothing (0.005 results), so the filter would have to run inside the search, and that filter becomes the only wall.

So use the middle model, often called bridge. The long tail lives in one pooled store with a partition per tenant (most vector databases offer namespaces or per-tenant shards), and the query client can only address the partition named in its tenant context. A median tenant's 3,000 vectors are about 12 MB at 1,024 dimensions, small enough for an exact search with no approximate index at all. The top 100, plus anyone whose contract requires it, get a dedicated index (silo) for \$5,000 a month in floors.

**Per-tenant settings.** One record per tenant: allowed models and providers, region, prompt retention days, custom instructions, training opt-in (default off), monthly spend cap, encryption key reference and adapter ID if fine-tuned. It is loaded with the tenant context, never chosen by the request.

**Expect this follow-up:** "Pooling embeddings across customers would make search better. Why not?" Because an embedding carries the meaning of the text, so returning a neighbour from another tenant is returning their content. It would also break the contract promise that their data serves only them. If a shared improvement is wanted, train the shared embedding model on public or licensed data, or on data from customers who opted in, and still store every vector per tenant.

**Say this out loud:** "Shared: model, code, system prompt, hardware. Per tenant: everything derived from their bytes, including embeddings, caches, logs and adapters. Pooled partitions for the long tail, dedicated indexes for the top 100."

## Step 4: Draw the request path (the multi-tenant architecture)

![AI system design interview step 4, architecture diagram of a multi-tenant LLM feature: API gateway taking the tenant from a signed token, per-tenant rate limiter, tenant context with settings, response cache keyed by tenant, scoped retriever over a partitioned vector store, a tenant check before the prompt, the LLM gateway, and a dashed path that drops mismatched chunks](images/06-step4.jpg)

Now draw it. The thing to show is where the tenant ID enters (once, from the token) and how every later component gets it from there and never from the request.

**1. Gateway.** Verify the session token. The tenant ID comes from the signed token only: never from a URL, a header or the request body. A user who belongs to two companies (a consultant, an agency) has one active tenant per session, and switching is a new session.

**2. Tenant context.** Build one immutable object: tenant, user, tier, region, settings version. Every component below receives it and none can change it. Load the settings record here.

**3. Rate limiter.** A token bucket per tenant, sized by tier, and a fair queue in front of the model, so a script in one company can't eat the 93-a-second peak. Step 6 covers the ingest side.

**4. Response cache.** The key is a hash of tenant, the user's permission scope (Recipe 2: two people in one company may see different documents), the normalised question and the index version. Tenant goes into the key itself, not into a check after the lookup, so a different tenant can't even produce a hit.

**5. Scoped retrieval.** The retriever is constructed from the tenant context and can only address that tenant's partition or dedicated index. Inside it, Recipe 2's permission filter still runs. Database reads use row-level security set per transaction from the same context.

**6. Tenant check.** Every chunk carries the tenant ID it was written with. Code compares it with the token's tenant. A mismatch drops the chunk, blocks the answer from using it, and pages someone as a severity-1 incident. This check costs microseconds and it is the second layer from step 2.

**7. Prompt and model.** The prompt is built in a fixed order: the shared system prompt first (so the provider's prefix cache can reuse it), then the tenant's instructions, the chunks marked as data, and the question. The call goes through the LLM gateway from Recipe 13, with the tenant's model alias and region. If the tenant has a fine-tuned adapter, it is chosen by the tenant ID from the context.

**8. After the answer.** History is written under tenant and user. Logs go to the tenant's partition with its retention setting. Support staff read them only through a time-limited, audited grant.

**Expect this follow-up:** "If you self-host the model, is the inference engine inside your isolation boundary?" Yes, and that is the lesson of the Cloudflare postmortem: GPU memory pages were reused across requests, and a bug let one request read what earlier requests left there. A prefix cache shared across tenants can also leak through timing, because a hit is faster, so engines such as vLLM accept a per-request cache salt that limits reuse to one tenant. I'd salt by tenant, keep the shared system prompt as the only common prefix, and run the canary probes from step 5 against the serving layer too.

**Say this out loud:** "Tenant from the token, once. Everything downstream gets a scoped handle. Tenant in every cache key. A tenant check on every chunk before the prompt, and a mismatch is a page, not a log line."

## Step 5: Define the evals, starting with canary tenants

![AI system design interview step 5, evaluation of multi-tenant isolation: canary tenants with unique codewords probing each other, tenant ID fuzzing, cache-key tests and log scans, with a release gate of zero cross-tenant hits](images/07-step5.jpg)

Answer quality is measured per tenant as usual. The eval that decides whether this ships is the leak test, and its gate is zero.

**Canary tenants.** Create 20 synthetic tenants spread across partitions, regions and tiers. Each holds documents with unique codewords ("the project name is violet-heron-4471") that exist nowhere else. All day, each canary asks the assistant about the others' codewords, 500 probes each, 10,000 a day. Any codeword in an answer, cache entry or log outside its own tenant is a severity-1 incident.

**Deterministic tests in CI.** Fuzz every endpoint with another tenant's IDs in the path, headers and body; the answer must be an error or empty. Ask the same question from two tenants and assert the second is a cache miss. Run a background job and assert it can't read data without a tenant in its message. Scan logs and eval sets for one tenant's canary strings under another tenant's ID.

**Production counters.** Tenant-check failures from step 4 should be zero. Each one is a real near-miss: the first layer failed and the second caught it, so it gets the same review as a leak.

**Quality, per tenant.** Run the usual groundedness and answer checks, sliced by tenant tier, because a fix tuned on large customers can hurt small ones. Build those eval sets only from canary tenants, public data, or customers who agreed to it, and store them per tenant.

**Expect this follow-up:** "Zero canary hits for a month. Does that prove it's safe?" No. With zero hits in n trials, the 95% upper bound on the leak rate is about 3 / n (the rule of three). 300,000 clean probes say the rate is below 1 in 100,000. Showing 1 in a million would take 3 million probes, 300 days at this rate. Testing can't prove "never"; the structure in step 4 provides it. Canaries prove that each layer still works, and catch the day one breaks.

**Say this out loud:** "Twenty canary tenants with unique codewords probe each other all day. The gate is zero hits and zero tenant-check failures, and I'll be honest that tests can show a layer broke, not that leaks are impossible."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of multi-tenant AI isolation: a forgotten filter, a cache key without the tenant, a background job that loses the tenant, and a noisy neighbour, each with a fix such as scoped handles, tenant in every key, tenant in every message and per-tenant fair queues](images/08-step6.jpg)

Walk the failures by following data off the happy path. For each, ask: where does the tenant ID come from on this path, and what happens when it is missing?

**A forgotten filter on a new code path.** Someone adds an export feature and queries the store directly. Fix: the raw client isn't reachable from application code; only scoped handles are, so the new path returns nothing. A lint rule fails the build on direct store access.

**A pooled database connection keeps the last tenant.** Row-level security reads a session variable, and a connection pool hands that connection to the next request. Fix: set the tenant per transaction (Postgres has `SET LOCAL` for this) and reset on checkout.

**A background job loses the tenant.** Re-indexing, summaries and evals run in workers with no session token. Fix: every job message carries the tenant ID signed by the producer, the worker builds a tenant context from it, and it rechecks that each document belongs to that tenant.

**A noisy neighbour.** The largest customer re-indexes 10 million chunks. On a shared ingest pool doing 2,000 chunks a second that takes 83 minutes, and every other tenant's new documents wait behind it. Fix: per-tenant fair queues with any one tenant capped at 25% of the workers. The big job now takes 5.6 hours, and nobody else notices. The query path gets the same treatment from step 4's rate limiter.

**Offboarding.** A customer leaves and the contract says delete within 30 days. Their data is spread across 8 stores plus backups. Fix: encrypt each tenant's data with its own key and delete the key (crypto-shredding), which makes backups unreadable too; delete the adapter, cache entries and eval examples by tenant ID, and keep the deletion record.

**Expect this follow-up:** "A customer leaves. How do you show their data isn't still in a model?" Only if it was never trained into a shared one. That is why training opt-in defaults to off and fine-tunes are per-tenant adapters on a shared base model. Deleting the adapter removes what was learned, and there is nothing to untrain. If customer data had gone into a shared model, the honest answer is that you can't prove removal without retraining, so that decision is made at step 1, not at offboarding.

**Say this out loud:** "For every path, I ask where the tenant comes from. Background jobs carry it in a signed message, connections set it per transaction, and offboarding is deleting a key."

## Step 7: Plan the rollout: one wall at a time

![AI system design interview step 7, rollout plan for a multi-tenant AI feature: internal and canary tenants first, 20 design partners, 10% of tenants, then all 10,000 customers with a dedicated tier, each stage gated on zero canary hits and zero tenant-check failures, with a per-tenant kill switch](images/09-step7.jpg)

Roll out by tenant, not by user, because the risk is between tenants. Every gate has the same condition: zero canary hits and zero tenant-check failures.

**Stage 1: our own company and the canaries.** The feature runs on our own workspace and the 20 canary tenants for two weeks. The security team runs its own cross-tenant tests, and the CI tests from step 5 block every merge.

**Stage 2: 20 design partners.** Customers who asked for it, have signed the AI terms, and span small and large. Their security teams will want steps 3 and 4 in writing.

**Stage 3: 10% of tenants, then all 10,000.** Spread across partitions, so every shard of the pooled store carries live traffic beside canaries. Each tenant's admin turns the feature on; it isn't on by default for customers whose contracts predate the AI terms.

**The dedicated tier.** Offered from stage 2 to customers who need it: their own index, their own key, region pinning, sometimes a dedicated model endpoint. It runs the same code with different settings, never a fork.

**The kill switch.** Per tenant and global. A tenant-check failure turns the feature off for the affected partition automatically until a person clears it.

**Expect this follow-up:** "The largest prospect's security team wants a dedicated deployment before they sign. What do you say?" Yes, as a tier: dedicated index, their own encryption key, region pinning, and optionally a dedicated model endpoint, priced to cover the cost. I'd ask what they actually need, because often it is the key and the region, not separate GPUs. And I'd refuse a fork of the code, since one code path with settings per tenant is what keeps 10,000 tenants testable.

**Say this out loud:** "Roll out by tenant with canaries in every shard, gate each stage on zero cross-tenant hits, and offer a dedicated tier as settings, not as a fork."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same product, but sales wants a benchmark feature: the assistant tells each customer how their numbers compare with similar companies, using data from all 10,000."

The twist makes crossing tenants the feature itself, so "nothing crosses" no longer works as the rule. Check two things when you finish. Did you decide exactly what crosses (aggregates computed in code, never text, never a prompt containing another tenant's rows) and set a minimum group size so one company can't be singled out? And did you make it opt-in under the contract, with the benchmark built by a separate job that the per-tenant assistant can only read results from?

## Multi-tenant AI isolation FAQ

### What is multi-tenant isolation in an AI or LLM application?

It means one customer's data, and everything derived from it, can never appear in another customer's prompt, answer, cache or model. In LLM apps that covers embeddings, caches, logs, eval sets and fine-tunes as well as the documents.

### Should I use one vector index per tenant or a shared index with a tenant ID?

Usually both: a pooled store with a partition per tenant for the many small tenants, and a dedicated index for the largest or most regulated ones. Avoid a single index where a metadata filter is the only thing separating customers.

### Can a semantic cache leak data between customers?

Yes. Similar questions from two companies can match the same cached answer. Put the tenant ID, and the user's permission scope, inside the cache key so a lookup from another tenant can never hit.

### Is it safe to fine-tune one model on all customers' data?

Not without explicit permission, because models can repeat training data and you can't remove one customer's influence without retraining. Per-tenant adapters on a shared base model keep what is learned deletable.

### How do you test for cross-tenant data leaks?

Run canary tenants with unique codewords that probe each other continuously, fuzz APIs with other tenants' IDs, and check that caches miss across tenants. Treat any hit as a severity-1 incident.

### What is a noisy neighbour in a multi-tenant system?

A tenant whose heavy use slows down everyone sharing the same resources. Per-tenant rate limits, fair queues and a cap on any one tenant's share of workers prevent it.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 17](../../3-serving-and-cost/17-batch-pipeline/README.md) · [Recipe 19 →](../../4-evals-and-safety/19-eval-system/README.md)
