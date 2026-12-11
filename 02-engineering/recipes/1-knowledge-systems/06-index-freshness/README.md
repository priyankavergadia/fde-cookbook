# Recipe 06: Design RAG Ingestion That Never Quotes a Deleted Document

[All recipes](../../README.md) · Knowledge systems · [Also on Substack](https://priyankavergadia.substack.com/p/design-rag-ingestion-that-never-quotes)

**▶ [Run the app for this recipe](../../../../apps/06-index-freshness/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design RAG ingestion and index freshness so a deleted policy document is never quoted by the assistant](images/01-cover.jpg)

## The interview question

> "A policy document was deleted yesterday and the assistant still quotes it today. Design ingestion so that can't happen."

**The short answer:** stop rebuilding the index on a schedule and process each change as it happens. Capture edits, deletes, renames and moves from every source system, key each document by a stable ID in a document registry, and write a tombstone for a delete before any slower work runs. Workers re-chunk and re-embed only what changed and swap versions in one step. A nightly reconcile compares ID lists with each source to catch the events that never arrived. Measure the time from delete to gone, and hold it to a target such as 5 minutes.

## The whole answer on one page

![One-page AI system design interview answer for RAG index freshness: clarify what deleted means, change volume and lag budget, document registry, ingestion architecture diagram with change capture, queue, workers, tombstones and nightly reconcile, evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify what "deleted" means and how fast it must be gone

![AI system design interview step 1, clarify requirements for RAG index freshness: a deleted policy document is still quoted by the assistant, four meanings of deleted, and a 5-minute target from delete to gone](images/03-step1.jpg)

Start with the two words in the question that are less clear than they look: "deleted" and "can't". Each one changes the design.

"Deleted" covers at least four events. The file was removed for good. It was moved to a recycle bin and can be restored for weeks. It was archived or unpublished. Or it was replaced by a newer version and the old one still sits in a folder. Add renames and moves, which look like a delete plus a new document to a pipeline that tracks files by path. Ask which of these the customer means. The usual answer is all of them.

"Can't happen" needs a number. The index is a copy of the source, and a copy always trails the original by some amount. So turn the sentence into a target the customer agrees to: when a policy is withdrawn at 9:00, what is the latest minute the assistant may still quote it? Assume the answer is 5 minutes for deletes and 15 minutes for edits. The two differ on purpose. A new document that shows up 15 minutes late is rarely noticed. A withdrawn policy quoted with a citation looks official, and someone will act on it.

Then ask what "still quotes it" includes. A new answer built from the old text is the obvious case. A cached answer, a saved answer and yesterday's conversation are three more, and none of them is fixed by fixing the index. Say that now and come back to it in step 6.

Last, scope. Permission changes are a separate feed with their own rules. Removing text from backups and logs for legal reasons is a project with the legal team, and you'd name it and leave it out of version one.

**Expect this follow-up:** "The old policy wasn't deleted. Version 4 replaced version 3, and both files are still there. Is that your problem?" Yes, and no delete event will ever fire for it. The fix is metadata: a status or an effective date on each policy, set by the team that owns the policy library, so the retriever returns only what is in force. If the source has no such field, the customer has to add one or name a folder that means "current". Ingestion can carry that signal into the index. It can't invent it.

**Say this out loud:** "When you say deleted, do you also mean archived, replaced or moved? And after a policy is withdrawn, how many minutes may the assistant keep quoting it?"

## Step 2: Estimate the change volume and the lag budget

![AI system design interview step 2, capacity estimation for RAG ingestion: 2 million documents, 30,000 changes a day split into edits, new documents, moves and deletes, and nightly rebuild staleness of 35 hours against a 5-minute freshness target](images/04-step2.jpg)

The numbers on the read side are the same as on Recipe 1. Today's estimate is on the write side: how much changes, how long a full pass takes, and how far that is from the target.

Size first. 2 million documents at about 10 chunks each is 20 million chunks. Say 1.5% of the documents change on a working day. That is 30,000 changes: 24,000 edits, 3,000 new documents, 1,800 moves and renames, and 1,200 deletes. On average it is about one change every three seconds. The average load is small.

Now the number that picks the architecture. A full crawl has to fetch every document through the source systems' APIs, and those are rate limited. Assume the customer's IT team allows 50 fetches a second. Then 2 million documents take 40,000 seconds, about 11 hours. A nightly rebuild that starts at midnight is done at 11:00. A document deleted just after the crawl passed it stays in the index until the next night's rebuild finishes: 24 hours plus 11, so up to 35 hours. That is 2,100 minutes against a budget of 5, or 420 times over. No rebuild schedule closes a gap that size, so the design has to process each change on its own.

The second number is the burst. One reorganisation can move a folder of 200,000 documents in a few minutes. If the pipeline treats a move as a delete plus a new document, it re-embeds all of them. At 20 documents a second that is 10,000 seconds, about 2.8 hours, and a delete that arrives behind that backlog waits 2.8 hours as well. So two rules come out of the arithmetic: a move must be a metadata update (200,000 rows at 1,000 a second is about 3 minutes), and deletes need their own lane in the queue.

Cost is the smallest number here. 27,000 edited and new documents a day, 10 chunks each, 500 tokens a chunk, is 135 million tokens. At an example price of \$0.10 per million tokens that is \$13.50 a day, about \$400 a month. Say it out loud so nobody optimises the wrong thing: the scarce resources are the source systems' API quota and the 5-minute budget. Embedding spend is not one of them.

**Expect this follow-up:** "Why not add workers and rebuild every hour?" Because workers aren't the limit. The 50 fetches a second belong to the customer's source systems, which also serve their staff, and at that rate a full pass takes 11 hours however many workers you run. Even a one-hour rebuild would miss a 5-minute budget by 12 times. A rebuild also spends nearly all its quota re-reading the 98.5% of documents that didn't change. Keep the full rebuild for the day the embedding model or the chunking changes.

**Say this out loud:** "A full crawl takes about 11 hours at your API limits, so a nightly rebuild can be 35 hours stale. With a 5-minute target I need to process changes as events."

## Step 3: Map each source's change signal and the document registry

![AI system design interview step 3, data model for RAG ingestion: change feed, webhooks and listing sweep per source, a document registry keyed by stable ID with version, content hash and status, and re-embedding only changed chunks](images/05-step3.jpg)

In other recipes this step lists sources and owners. Today, ask one more thing of every source: how does it tell you that something changed, and does that include deletes?

Three sources, three kinds of signal. The document management system holds 1.2 million documents and offers a change feed: you keep a cursor, ask "what changed since this cursor?" and get back edits, moves and deletes. Microsoft Graph's delta query and Google Drive's changes feed work this way. The wiki holds 0.5 million pages and sends webhooks. A webhook is a notification, and notifications get dropped, so treat one as a hint to go and read the changes. The file shares hold 0.3 million files and offer nothing. The only way to see a delete there is to list what exists and notice what is missing.

Next, the table that makes the rest possible: a document registry with one row per document. It holds the source and the source's own stable ID, the current path and title, the version, a hash of the content, a status (live or tombstoned), the IDs of its chunks and the time it was last synced. Every chunk in the index carries its document ID and version.

The key is the stable ID. Never use the path or the URL. With a path as the key, a rename creates a second document under the new path, and the copy under the old path stays for ever because nothing was deleted. With a stable ID, a rename or a move updates one row and re-embeds nothing.

The hashes decide how much work an edit costs. If the document's content hash hasn't changed (someone edited a property, or opened and saved it), skip it. If it has, re-chunk, hash each chunk, and embed only the chunks whose hash is new. This works only if chunk boundaries are stable. Fixed-size windows shift every boundary after an inserted sentence, so every hash changes. Chunking by headings and paragraphs keeps an edit to one section inside one or two chunks.

Name the trade-off. If a typical edit touches 2 of 10 chunks, chunk hashes cut the day's work from 270,000 embeddings to 78,000, which saves about \$10 a day at the example price. That alone would not justify the code. The reasons to do it are that unchanged chunks keep their IDs, and that the saving grows 100 times the day you add an LLM-written summary to every chunk. In version one, replacing all of a changed document's chunks is acceptable.

**Expect this follow-up:** "The file shares have no change feed and no delete events. How do you hit 5 minutes there?" With a listing sweep. Listing is cheap compared with fetching: 300,000 IDs at 1,000 a page is 300 pages, about a minute at 5 pages a second. Sweep every few minutes, compare the list with the registry, and tombstone what is gone. If IT won't allow that load, the honest answer is a slower target for that source, written down and agreed, or moving the policy library to a source that has a feed.

**Say this out loud:** "For each source: can it send me deletes and moves, or only what exists right now? And does every document have an ID that survives a rename?"

## Step 4: Draw the ingestion path (the architecture)

![AI system design interview step 4, architecture diagram for RAG ingestion: source systems, change capture, queue, chunk and embed workers, search index, document registry, tombstone fast lane for deletes, nightly reconcile and a retriever that drops stale chunks](images/06-step4.jpg)

Now draw the architecture. Earlier days drew the path a question takes. Today's path is the one a change takes, from a source system to the index, with two dashed lines for the cases the main path misses.

**Change capture.** One small service per source reads the change feed from its saved cursor, or receives a webhook and then reads the feed. It puts one message on the queue per changed document, holding only the document ID and the kind of change. The cursor is saved after the messages are safely on the queue, so a crash replays a few changes and never skips any. A poll every 60 seconds backs up the webhooks.

**The queue.** A durable log, partitioned by document ID so that two changes to one document are handled in order. It has two lanes. Deletes go in a fast lane that nothing else can block. Everything else waits in the normal lane, where repeated changes to one document inside 30 seconds collapse into one message, because an editor that saves automatically can send fifty.

**Workers.** A worker never trusts the message. It takes the document ID and asks the source for the document as it is now. If the source says it doesn't exist, that is a delete. If the content hash matches the registry, there is nothing to do. Otherwise it chunks, embeds the changed chunks and writes them. Because every message leads to "make the index match the source for this ID", a message delivered twice or late does no harm.

**Tombstones.** A delete is one write: the registry row's status becomes tombstoned, with the time and the version. It is done in about a second, before any chunk is removed from the index. Removal can lag, because many vector indexes only mark a deleted entry and clear it out later during compaction. The tombstone stays for 30 days so that a late "updated" message for the same document can't bring it back.

**Edits swap by version.** The worker writes the new chunks tagged with version N+1, flips the registry row to N+1 in one write, then removes the chunks of version N. Skip this and you get orphan chunks: a document shrinks from 10 chunks to 7, chunks 1 to 7 are overwritten, and chunks 8 to 10 of the old version stay searchable.

**The read side.** The retriever takes its top 50 candidates and checks each one's document ID and version against the registry, an in-memory lookup of about a millisecond. Tombstoned documents and old versions are dropped before reranking. Well under 1% of candidates are stale at any moment, so filtering after the search costs nothing in quality here. The rule is that the registry decides what is live, and the index is allowed to trail it.

**Nightly reconcile.** List every ID and version from each source and compare with the registry. 2 million IDs at 1,000 a page is 2,000 pages, about 7 minutes. An ID in the registry that the source no longer lists gets a tombstone. An ID the source lists that the registry lacks, or a version that differs, goes on the queue. The reconcile reads lists only and fetches nothing unless it finds a difference.

Add up the delete path: up to 60 seconds to capture, 10 seconds in the fast lane, 1 second to write the tombstone. That is 71 seconds against a budget of 300. What you chose not to build: a streaming platform with exactly-once delivery. At-least-once delivery with workers that re-read the source gets the same result with far less to operate.

**Expect this follow-up:** "That is 71 seconds. The question says can't. Can you get to zero?" Only by asking the source at answer time. Before the prompt is built, check the final 8 documents against their source systems in parallel: does each still exist, at the version that was indexed? That costs about 100 ms, adds load to the source on every question, and ties the assistant's uptime to the source's. So offer it per source: on for the policy library, where one stale quote is expensive, and off elsewhere, where the 5-minute target stands.

**Say this out loud:** "A delete is one write to the registry, in its own lane, and the retriever checks the registry before anything reaches the model. The index can lag. The registry can't."

## Step 5: Define the evals, starting with the delete probe

![AI system design interview step 5, evals for RAG index freshness: delete probe test with a zero gate, delete lag p99 under 5 minutes, edit lag p95 under 15 minutes and reconcile drift under 0.01 percent](images/07-step5.jpg)

Answer quality has its own evals from earlier days. Today's evals ask a different question: is the index telling the truth about the sources right now?

**The delete probe.** Create a probe document in each source containing a made-up fact that exists nowhere else. Confirm the assistant can find it. Delete it, wait out the budget, and ask again. The assistant must return nothing. The check is exact string matching on the made-up fact, in code, so it gives the same result every run. Before release, run 300 probes: 3 sources times 5 kinds of change (delete, an edit that shrinks the document, rename, move, restore from the recycle bin) times 20. The gate is zero stale answers out of 300. After release the probes keep running every hour, and they become the alarm.

**Lag on real changes.** Every change has a timestamp at the source. Record when it took effect in the registry, and report the difference per source and per kind of change. Targets: 99% of deletes within 5 minutes, 95% of edits within 15. Also alert on the age of the oldest unprocessed message. That one number rises before any target is missed.

**Reconcile drift.** The nightly reconcile reports how many differences it found: missed deletes, missed edits, orphan chunks. The target is under 0.01% of documents, which is 200 out of 2 million. Watch the trend more than the level. A jump on one source means its feed is broken, and each missed delete is traced to the event that should have carried it.

**The golden set.** Each question in the quality test set is pinned to the document ID and version its expected answer came from. When that document is tombstoned or changed, the case is flagged for review. Without the pin, the eval marks the system wrong for refusing to quote a deleted policy.

**Expect this follow-up:** "The probes pass, and a user still got an answer from a deleted policy. How?" Probes cover the paths you thought of. Look for the ones you didn't: a cached answer, a second copy of the same PDF saved in another folder, or an archived version that was never deleted. Because every answer logs the document IDs and versions it cited, one query shows which document served it and whether the registry called it live at that moment. Then add that path to the probe suite.

**Say this out loud:** "I'd plant a document, delete it, and ask about it 5 minutes later. If the assistant can still quote it, the release is blocked."

## Step 6: Walk the failure modes: where a deleted document survives

![AI system design interview step 6, failure modes of RAG ingestion: a deleted document survives in orphan chunks, the answer cache, chat history, the eval set and an old backup, each with a fix](images/08-step6.jpg)

Walk through what breaks. For this question the useful list is every place the deleted text can still be read after the index has let go of it.

**A dropped or late event.** The feed misses a delete, or an old "updated" message arrives after it. The reconcile catches the first. Tombstones and workers that re-read the source handle the second.

**Two indexes.** Keyword search and vector search are separate stores. A delete that reaches one and fails on the other leaves the document findable. This is why the registry check sits after both.

**The answer cache.** A cached answer was written from yesterday's passages. Store the document IDs and versions each cached answer used, and check them against the registry on every cache hit. One stale source means the entry is thrown away.

**Conversation history and saved answers.** Yesterday's answer sits in the thread, and a follow-up today can quote it. Keep document IDs in the history and leave passage text out, so a follow-up retrieves again. A saved or shared answer shows its date and rechecks its sources when opened. You can't unsay what was said yesterday, and you should tell the customer that plainly.

**Backups.** Restore last week's index snapshot and every document deleted since then is back. Keep the tombstone log longer than the oldest backup you would restore, and replay it or run a reconcile before the restored index serves traffic.

**Copies.** The same PDF was saved in three folders and one was deleted. The other two are separate documents with their own IDs. The content hash in the registry shows which documents are identical, so you can report them to the owner. Deleting them is the owner's call.

**Expect this follow-up:** "One night the reconcile says 40% of a source is missing. What happens?" Nothing automatic. A source rarely loses 40% of its documents overnight. An expired token or an API error that returns an empty list is far more likely. Put a circuit breaker on the reconcile: if it wants to tombstone more than 1% of a source, 12,000 documents for the largest one, it stops and pages a person. Tombstones are reversible for 30 days, so a wrong one is a flag to flip back with nothing to re-embed. A real bulk delete waits for a human to approve it.

**Say this out loud:** "Removing it from the index is the easy part. I'd also check the cache, the conversation history, the eval set and the backups, because each one is a copy."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for event-driven RAG ingestion: first reconcile, shadow mode, zero stale probes gate, cutover by source from wiki to file shares, and rollback to the nightly rebuild](images/09-step7.jpg)

Finish with how this replaces what is running today. There is already an index and a nightly job, so the rollout is a migration.

Start with one full reconcile against the existing index to fill the registry. It will find the dead documents that are there today: deleted files, old paths left behind by renames, orphan chunks. Expect a real number. Say 3%, which is 60,000 documents. Show it to the customer before changing anything, because it explains the complaint in the question better than any diagram.

Then run the event pipeline in shadow for 2 weeks. It writes to a second index while the nightly rebuild keeps serving users. Compare the two daily, and measure lag and reconcile drift on real changes.

Agree the gate before the shadow starts: zero stale answers on the 300 probes, 99% of deletes within 5 minutes for 7 days in a row, and drift under 0.01%. Then switch one source at a time, starting with the one that has the best change signal: the wiki, then the document management system, then the file shares.

Keep the nightly rebuild running for a month. Rolling back means pointing the retriever at the rebuilt index again, with staleness back to what it was. Name the sign-offs: each source's IT owner for API quota and webhooks, the owner of the policy library for the 5-minute target and the "current" flag from step 1, and whoever is paged when lag breaches at night.

Left out of version one, on purpose: erasing text from logs and backups for legal reasons, any target under a minute, and fine-tuning a model on these documents. A model that was trained on a document can't forget it with a tombstone.

**Expect this follow-up:** "IT won't allow webhooks on the document system and caps you at 10 requests a second. Now what?" Poll the change feed once a minute. It is one request and it returns only what changed. The steady load of about one change every three seconds fits well inside 10 a second. Deletes and moves still meet the target, because a tombstone or a registry update needs no fetch. What gets slower is a bulk edit: 200,000 changed documents at 10 a second take about 5.6 hours, and the first backfill of 1.2 million takes about 33 hours. Tell the customer that edit freshness is what their limit buys less of.

**Say this out loud:** "I'd run the new pipeline in shadow next to the nightly rebuild, switch one source at a time, and keep the rebuild as the way back."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Design ingestion for an assistant over a 4-million-page product documentation site published in 12 languages. When a page is corrected in English, the assistant must not quote the old text in any language."

The twist is that the 11 translations become wrong without changing. No event fires for a German page when its English original is corrected, and the new translation may arrive days later. Check two things when you finish. How does your registry link a translated page to the version of the original it was translated from? And what does the assistant say in German while the German page is behind?

## RAG index freshness and ingestion FAQ

### How do you keep a RAG index up to date?

Process changes as events. Read each source system's change feed or webhooks, re-chunk and re-embed only the documents that changed, and apply deletes right away. Add a scheduled reconcile that compares ID lists with each source to catch missed events. A nightly full rebuild alone is too slow and does not notice deletes.

### How do you handle deleted documents in RAG?

Mark the document as deleted in a registry the retriever checks on every query, then remove its chunks from the vector and keyword indexes in the background. Also clear the places the old text was copied to: cached answers, conversation history, saved answers and evaluation sets.

### What is a tombstone in a search or vector index?

A tombstone is a marker that says a document was deleted, kept in place of the document for a period of time. It lets a delete take effect in one fast write, hides the document while its chunks are still being removed, and stops a late or out-of-order update from bringing the document back.

### Do you have to re-embed a whole document when it changes?

No. Hash the document and each chunk. Skip documents whose content hash is unchanged, and embed only the chunks whose hash is new. This needs chunk boundaries that stay put when text is inserted, so chunk by headings and paragraphs. A full re-embed is still needed when the embedding model or the chunking method changes.

### Should RAG ingestion use webhooks or polling?

Use both. Webhooks are fast but can be dropped, so treat one as a hint and read the source's change feed from a saved cursor. Poll the same feed on a short interval as a backstop. For sources with neither, list the document IDs on a schedule and compare them with what you have.

### How do you measure index freshness?

Measure the time from a change at the source to the moment it takes effect in search, per source and per kind of change, and set targets such as 99% of deletes within 5 minutes. Back it with probe documents that are created, deleted and then asked about, and with the number of differences each reconcile finds.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 05](../../1-knowledge-systems/05-text-to-sql/README.md) · [Recipe 07 →](../../2-agents/07-coding-agent-ci/README.md)
