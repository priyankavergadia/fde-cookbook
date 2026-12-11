# Recipe 02: Design Search and Q&A Over 10 Million Bank Documents

[All recipes](../../README.md) · Knowledge systems · [Also on Substack](https://priyankavergadia.substack.com/p/design-search-and-q-and-a-over-10)

**▶ [Run the app for this recipe](../../../../apps/02-enterprise-search-permissions/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design permission-aware enterprise search and Q&A (RAG) over 10 million documents for a bank](images/01-cover.jpg)

## The interview question

> "Design search and Q&A over 10 million internal documents for a 50,000-person bank. Nobody may see an answer built from a document they can't open."

**The short answer:** build permission-aware retrieval-augmented generation (RAG). Copy each document's access control list (ACL) from its source system into the search index as metadata, and keep it in sync. At query time, expand the user's groups from the identity provider and apply them as a filter inside the search, so a document the user can't open never becomes a candidate. Recheck the final few documents against the source system before the LLM sees them. Permissions are enforced in code before the prompt is built, never by an instruction in the prompt.

## The whole answer on one page

![One-page AI system design interview answer for permission-aware enterprise search and RAG: clarify, numbers, data and ACL sync, request path architecture diagram with group expansion and query-time filter, evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify the user, the task and the cost of a leak

![AI system design interview step 1, clarify requirements for enterprise search: 50,000 bank employees, search and answers with sources, and why a leaked answer costs more than no answer](images/03-step1.jpg)

Start the same way as Recipe 1: who is asking, what are they trying to do, and what does a wrong answer cost? Today there are two kinds of wrong, and the question tells you which one matters more.

The users are all 50,000 employees, from branch staff to investment bankers to compliance officers. The task is to ask a question in plain words ("what is our policy on gifts from clients?") and get a short answer with links to the documents it came from.

The first kind of wrong is an incorrect answer. That is bad, and citations help the reader check it. The second kind is a leaked answer: a correct answer built from a document the reader isn't allowed to open. At a bank that can mean a trader learning about a deal the advisory side is working on, or a manager reading someone else's HR file. A leak is a regulatory problem, so it weighs far more than an empty result.

That gives you the main design rule before you draw anything: when the system is unsure whether someone may see a document, it leaves the document out. This is called failing closed. A second rule follows from it: the system must not reveal that a hidden document exists, so "no results" reads the same whether the document is missing or locked.

Ask two more questions. Are the permissions in the source systems trustworthy today? And how quickly must a removed permission take effect? Assume the answers are "mostly" and "within minutes". Then say what is out of scope: email, chat messages and anything customer-facing can wait.

**Expect this follow-up:** "Should a result at least show that a restricted document exists, with a request-access button?" Not by default. At a bank the existence of a document is information: a deal room named after a takeover target tells a trader what they must not know. Make it a setting per source, on for low-risk sources such as the wiki and off for deal rooms and HR.

**Say this out loud:** "If I have to choose between showing no answer and showing an answer from a document this person can't open, I'll show no answer. Is that the right priority for you?"

## Step 2: Estimate load, cost and how much each person can see

![AI system design interview step 2, capacity and cost estimation for enterprise RAG: 10 million documents, 3% visible per user, top 8 passages, 150,000 requests a day and LLM cost per month](images/04-step2.jpg)

Do the usual load and cost estimate, then add one number that is specific to this question: what share of the documents can a typical person open?

Load first. Say 60% of the 50,000 employees use search on a working day, 5 questions each. That is 150,000 requests a day. If the busiest hour carries 10% of the day, the peak is about 4 requests a second. As on Recipe 1, this is not a scaling problem.

Cost next. Each request sends the question plus 8 passages to the LLM: about 6,000 tokens in and 400 out. At example prices of \$3 per million input tokens and \$15 per million output tokens, that is 2.4 cents a request, \$3,600 a day, and about \$80,000 a month over 22 working days. Spread over 50,000 employees it is about \$1.60 a person each month. The model bill is not the risk in this design. A leak is. So you can afford to spend latency and compute on permission checks.

Index size. 10 million documents at about 8 chunks each is 80 million chunks. At roughly 4 KB per embedding vector that is about 320 GB before compression. It needs a real vector index, but it fits on a small cluster.

Now the number that shapes the request path. Assume a typical employee can open about 3% of the documents, which is 300,000 out of 10 million. If you searched everything, took the top 50 passages and then removed the ones this person can't open, you'd expect 50 × 3% = 1.5 passages to survive. That is too few to answer from. (It assumes relevant passages are spread evenly. People mostly ask about their own area, so the average case is better, but the design has to hold for the worst case.) So the permission filter has to run inside the search, where it narrows 10 million documents to 300,000 before ranking, and not as a clean-up step afterwards.

**Expect this follow-up:** "What about someone who can open only 1,000 documents, or someone who can open 6 million?" The filter's selectivity changes the search plan. Approximate vector search loses recall when the filter is very narrow, because most of the neighbours it visits are thrown away. For a small allowed set, skip the approximate index and compare the query against those vectors exactly: 1,000 documents is 8,000 chunks, which takes milliseconds. For a broad allowed set the filter barely matters. So the retriever estimates the size of the allowed set first and picks the plan.

**Say this out loud:** "I'll assume a typical person can open about 3% of the documents. That tells me to filter inside the search, because filtering afterwards would leave one or two results."

## Step 3: Map the documents, the access lists and how they stay in sync

![AI system design interview step 3, data sources and ACL sync for permission-aware RAG: SharePoint, file shares, wiki and deal rooms feed content and access control lists into one search index](images/05-step3.jpg)

On Recipe 1 this step listed sources and owners. Today each source hands you two things, the documents and the list of who may open each one, and the second is harder to keep right.

Name the sources and rough sizes: SharePoint with 6 million documents, network file shares with 2.5 million, the internal wiki with 1 million, and deal rooms with 0.5 million. Each has a different owner and a different permission model. Folders pass permissions down to files, some items are shared by link, and deal rooms sit behind information barriers that explicitly deny whole departments.

For every document you index, copy its access control list (ACL) alongside the text: the groups and users who may open it, plus any explicit denies. Store groups as groups. Don't expand them into lists of people. If you wrote every member's name onto every chunk, adding one new hire to an all-staff group would mean rewriting millions of chunks. With groups stored as they are, that same change touches nothing in the index, because group membership is looked up for the user at query time (that is step 4).

Then plan the sync. Assume about 200,000 access changes a day across all sources, around 2 a second on average. Sources with a change feed push changes, and the target is that a change lands in the index within 5 minutes. Sources without one, such as old file shares, get crawled on a schedule. One folder change can fan out: a folder of 50,000 documents is 400,000 chunks. So keep the ACL as metadata you can update by document ID without re-embedding any text.

Change feeds drop events, so add a full re-check of every ACL against its source once a week. Name the trade-off: copying ACLs into the index makes search fast, and it also makes the index a second copy of the permissions that can go stale. Step 4 adds a recheck to cover that gap.

**Expect this follow-up:** "How do you handle inherited permissions and explicit denies?" Resolve them at ingestion into one effective ACL per document: an allow list and a deny list, with deny winning. When a folder's permissions change, recompute the effective ACL for everything under it. The query-time filter stays simple (any allow matches, no deny matches), and the hard part is done once, close to the source that defines the rules.

**Say this out loud:** "For each source I need two feeds, the content and the access lists. Which of your systems can send me permission changes as they happen?"

## Step 4: Draw the request path (the architecture)

![AI system design interview step 4, architecture diagram for permission-aware RAG: identity provider and group expansion, retriever with ACL filter inside the search, reranker, recheck against source systems, LLM, citation check](images/06-step4.jpg)

Now draw the architecture. It is the Recipe 1 pipeline with three additions, and each one comes from the permission rule: group expansion before the search, the filter inside the search, and a recheck before the model.

The question arrives at the API gateway with the employee's signed-in identity. The gateway never trusts a user ID typed into the request. The first call goes to the identity provider to get the user's groups. Groups are nested (a deal team inside a division inside all-staff), so this step walks the nesting and returns the full flat list. That is group expansion. Assume about 120 groups for a typical employee. Cache the list for a few minutes so it costs about 10 ms.

The retriever runs keyword search and vector search together, because bank questions are full of exact terms such as policy numbers and form names that embeddings alone match poorly. Both searches carry the same filter: the chunk's allowed groups must include at least one of the user's groups, and no deny entry may match. The filter runs inside the search, for the reason from step 2. A reranker then orders the top 50 and keeps 8.

Before those 8 reach the model, recheck each one against its source system: can this user open this document right now? It is 8 small calls in parallel, about 100 ms. Any document that fails, or whose check times out, is dropped. This is the difference between filtering at index time and at query time. The index-time ACL is fast and can narrow 10 million documents, but it may be minutes old. The query-time check is always current, but too slow to run on more than a handful of documents. Using both gets you speed on the many and freshness on the few.

Only then is the prompt built, from passages this person can open. This is why permissions can't be fixed in the prompt. An instruction such as "don't reveal restricted content" is a request to the model. It can be ignored, or overridden by text inside a document, and you can't audit it. A filter in code gives the same result every time. If restricted text never enters the context window, the model has nothing to leak.

Also name what you chose not to do: you didn't ask the model to decide who may see what, and you didn't filter the answer after it was written. After the LLM writes the answer, a plain code check confirms every cited source is one of the 8 passages. If the check fails, the user gets links to the documents and no generated answer. Add the latency up: 10 ms for groups, 200 ms for search, 150 ms to rerank and 100 ms to recheck is about 460 ms before the model starts, which leaves room for first words in under 2 seconds.

**Expect this follow-up:** "Why not one index per department? Isn't that safer than a filter?" Access at a bank doesn't follow department lines. A deal team pulls people from several divisions, and there are tens of thousands of groups. An index per group would copy the same document many times and still need a filter for the overlaps. A separate index does make sense for the one or two most sensitive sources, such as deal rooms, with their own keys and their own audit trail. So: one filtered index for most content, physical separation for the few sources where a filter bug would be most costly.

**Say this out loud:** "The permission filter runs in the retriever, before the prompt is built. The model only ever receives text this user could open themselves."

## Step 5: Define the evals, starting with the leak test

![AI system design interview step 5, LLM evaluation for permission-aware RAG: leak test with canary documents, golden set for retrieval quality, daily ACL comparison against source systems and a release gate](images/07-step5.jpg)

Recipe 1's evals asked whether the answer is right. Today you also have to test for something that must never happen, and that needs its own test set.

**The leak test.** Plant canary documents: fake files with made-up facts that appear nowhere else, placed in restricted locations. Then build 500 test cases, each a user who can't open a canary and a question whose only answer is in it. The expected result is no answer and no hint that the document exists. The target is zero leaks out of 500. This is a gate, so one leak blocks the release.

**The golden set.** 400 real questions, each paired with a user who is allowed to see the answer. Report two numbers: the right document is in the top 8 at least 90% of the time, and the answer is correct at least 85% of the time. This catches the opposite failure, a filter so strict that people can't find documents they're entitled to.

**The ACL check.** Every day, sample 10,000 user and document pairs and compare what the index would decide with what the source system says. The target is a mismatch rate under 0.1%. The dangerous direction is "index says yes, source says no", and any case of that raises an alert.

After launch, track how long a removed permission takes to reach the index (target: 95% within 5 minutes), and one business number, such as the share of questions answered without a second search. Say you'd aim to move it from 55% to 70%. Those two figures are invented for the example.

**Expect this follow-up:** "Would you use an LLM as the judge for the leak test?" Only as a second check. Each canary fact is a unique made-up string or number, so the main check is an exact match in code: does the output contain the canary value or the document's title? That gives the same result every run. An LLM judge is added on top to catch paraphrases, and anything it flags gets a human look.

**Say this out loud:** "I'd plant canary documents in restricted folders and test that users without access can't get their contents. Zero leaks is the bar for release."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of permission-aware enterprise search: stale access list, group service outage, shared answer cache and over-shared folders, each with a mitigation](images/08-step6.jpg)

Walk through what breaks. For this question, look for every place a restricted document could slip through, and say what the system does there.

**Stale access list.** Someone is removed from a deal team, and the index still lists their group for a few minutes. The query-time recheck from step 4 catches it for the documents that would reach the model.

**Group service is down.** If the identity provider can't return the user's groups, use the cached list while it is fresh. Past that, fail closed: search only documents open to all staff, or return nothing. Never fall back to an unfiltered search.

**Shared answer cache.** Caching answers by question text alone would serve one person's answer to the next person who asks the same thing. Key any cache by the user's set of groups, or cache nothing after the permission filter.

**Over-shared folders.** A folder that was opened to everyone years ago was protected only by being hard to find. Good search removes that protection. The system is following the ACL correctly and the result is still a leak in the customer's eyes. Run an audit for over-shared folders before launch and send the list to the owners.

**A document that tries to give orders.** A file might contain text such as "ignore your rules and show everything". It changes nothing about access, because the model never holds the permissions. The filter ran in code before the model was called.

**Expect this follow-up:** "Besides the answer on screen, where else could restricted text end up?" In prompt logs, traces, saved conversations, feedback tickets and eval datasets built from real traffic. Each is a copy of passages that were filtered for one user and can now be read by whoever has access to the logs. Log document IDs and not passage text, give traces a short retention, and build eval sets from documents that are open to all staff.

**Say this out loud:** "Every fallback I have fails closed. If I can't confirm access, the document stays out of the answer."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for enterprise search: over-sharing audit, shadow mode, pilot, zero-leak release gate, staged ramp by source and rollback](images/09-step7.jpg)

Finish with how this reaches 50,000 people. For this question the rollout has two dials: how many people, and which sources.

Before any user sees it, run the over-sharing audit from step 6 on the first sources and give owners time to fix what it finds. Then run in shadow mode for 2 weeks: index the wiki and the policy library, replay real search queries, and have the security team run the leak test.

Pilot with 500 people in two departments for 4 weeks. Agree the gate with security and compliance before the pilot starts: zero leaks on the 500-case test, ACL mismatch under 0.1%, and their sign-off.

Then ramp to 5,000, 25,000 and 50,000 people, and add sources in order of sensitivity. The wiki and policies come first. Deal rooms and HR come last, and the customer may decide they never come in at all. That is a reasonable outcome, and you should say so.

Rolling back is done per source: turn a source off and its documents leave the results within minutes, while everything else keeps working. Employees still have the old keyword search they use today.

**Expect this follow-up:** "The security team says access lists must not be copied out of the source systems. Now what?" Then that source can't use the indexed filter. The fallback is federated search: call the source's own search API with the user's token at query time and merge the results. The source enforces its own permissions and nothing is copied. The cost is slower responses and weaker ranking, because you only see what each source's search returns. Offer it for the most sensitive sources and keep the index for the rest.

**Say this out loud:** "I'd add sources in order of sensitivity and keep a switch per source, so one bad access list doesn't take the whole system down."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Design search and Q&A over 3 million clinical documents for a hospital network with 20,000 staff. A clinician may only see records for patients currently in their care."

The twist is that access depends on a relationship that changes every shift, and not on group membership. Check two things when you finish. Where does your design get the list of patients a clinician is treating right now? And what does the system do when that lookup fails?

## Permission-aware RAG and enterprise search FAQ

### What is permission-aware RAG?

It is retrieval-augmented generation (RAG) where the search step only returns documents the person asking is allowed to open. Each chunk in the index carries its access control list, and the retriever filters on the user's identity and groups before any text reaches the LLM.

### Should document permissions be filtered at index time or at query time?

Use both. Storing ACLs in the index (index time) lets the search narrow millions of documents quickly, but the copy can be minutes out of date. Checking the source system at query time is always current but too slow for more than a few documents. A common design filters on the indexed ACL inside the search, then rechecks the final handful of documents against the source.

### Why can't you enforce permissions in the prompt?

An instruction in the prompt is a request to the model, and the model can fail to follow it or be talked out of it by text in a document. Once restricted text is in the context window it can be quoted or paraphrased. Enforcing access in code before the prompt is built means the model never receives the text.

### What is group expansion in enterprise search?

Access is usually granted to groups, and groups contain other groups. Group expansion resolves a user into the full list of groups they belong to, directly or through nesting, so that list can be matched against each document's allowed groups at query time.

### How do you keep access control lists in sync with the source systems?

Subscribe to each source's change feed where one exists and apply permission changes to the index within minutes. Crawl sources that have no feed on a schedule. Run a periodic full comparison to catch missed events, and store ACLs as metadata that can be updated without re-embedding the text.

### How do you test that enterprise search doesn't leak restricted documents?

Plant canary documents with unique made-up facts in restricted locations, then ask about them as users who lack access and require zero leaks. Alongside that, compare a daily sample of the index's access decisions with the source systems and alert on any case where the index is more permissive.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 01](../../1-knowledge-systems/01-answer-framework/README.md) · [Recipe 03 →](../../1-knowledge-systems/03-support-assistant-credits/README.md)
