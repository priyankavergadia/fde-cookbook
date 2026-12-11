# Recipe 04: Design a Pipeline for 200,000 Claim Documents a Day

[All recipes](../../README.md) · Knowledge systems · [Also on Substack](https://priyankavergadia.substack.com/p/design-a-pipeline-for-200000-claim)

**▶ [Run the app for this recipe](../../../../apps/04-document-extraction-review/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design a document extraction pipeline with OCR, vision models and human review for 200,000 insurance claim documents a day](images/01-cover.jpg)

## The interview question

> "An insurer receives 200,000 claim documents a day: PDFs, scans, photos of handwritten forms. Design the pipeline that turns them into structured records."

**The short answer:** build a queue-based document extraction pipeline. Classify each document, then read it with the cheapest reader that works: the text layer for digital PDFs, OCR for clean scans, a vision model for photos and handwriting. Extract into a typed schema where every field carries its value, its location on the page and a calibrated confidence. Validate every record in code against rules and the policy system. Auto-approve the records that pass, send the uncertain ones to a human review queue sized to the staff the insurer really has, and turn every reviewer correction into evaluation data.

## The whole answer on one page

![One-page AI system design interview answer for a document extraction pipeline: clarify, numbers and reviewer headcount, data and schema, pipeline architecture diagram with OCR, vision model, validation, confidence and human review queue, evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify the output, the deadline and the cost of a wrong field

![AI system design interview step 1, clarify requirements for document extraction: PDFs, scans and photos of handwritten claim forms become one structured record with four critical fields for the claims system](images/03-step1.jpg)

Start as on Recipe 1: who uses the output, what do they do with it, and what does a wrong answer cost? The user here is a claims system and the adjusters behind it, so the questions are about fields and deadlines.

Ask what the records feed. Say they open or update a claim in the claims system, and an adjuster picks the claim up from there. That makes some fields far more important than others. Assume 12 fields per document on average, and 4 of them are critical: policy number, claimant, date of loss and claimed amount. A wrong policy number attaches the claim to someone else's policy. A wrong amount can be paid.

There are two kinds of wrong, as on Recipe 2. If the pipeline is unsure and sends a field to a person, the cost is a minute of staff time and a short delay. If it writes a wrong value with no flag, nobody looks again. The second kind is much more expensive, so the rule is: when unsure, send it to a person.

Ask about the deadline. Nobody is waiting on a screen. Assume the insurer wants a record in the claims system within 4 hours of arrival, and within 24 hours if a person had to review it. That allows queues and retries.

Ask how the work is done today and by how many people. Assume a keying team types each document in about 4 minutes, and that the insurer can keep 60 trained reviewers on the new process. That headcount is a design input. Then set the scope: this pipeline reports what is on the page. Deciding whether to pay the claim and detecting fraud are separate systems that consume its output.

**Expect this follow-up:** "What accuracy do you need?" One number is the wrong shape for the answer. Accuracy is set per field by the cost of an error, and it is measured per document, because one wrong critical field spoils the whole record. The honest baseline is the current keying team, measured by having two people key the same sample and comparing. The target is to be at least as good as that baseline on the four critical fields, with far fewer people.

**Say this out loud:** "Which fields can cost you money if they're wrong, and how many reviewers can you staff? Those two answers set most of my design."

## Step 2: Estimate throughput, cost per document and reviewer headcount

![AI system design interview step 2, capacity estimation for a document extraction pipeline: 200,000 documents a day, 93% straight through, 7% to human review, 54 reviewers, extraction cost of 1 cent versus review cost of 92 cents](images/04-step2.jpg)

A batch pipeline needs three estimates: throughput, cost per document, and the one that decides this design, how many documents your reviewers can look at.

Throughput first. 200,000 documents at about 3 pages each is 600,000 pages a day. The average is about 2 documents a second, but mail-room scans arrive in batches. If 40% of the day lands in a 3-hour morning window, the peak is about 7 documents, or 22 pages, a second. At roughly 5 seconds of model time per page, that is about 110 calls in flight. A queue in front of a worker pool handles it. Model rate limits are the real ceiling, and the 4-hour deadline absorbs the wait.

Cost next. Assume the mix is 50% digital PDFs, 35% scans and 15% phone photos, many handwritten. Routing each kind to the cheapest reader that works (step 4) comes to about \$2,000 a day at example prices: about 1 cent a document, or \$60,000 a month. Sending everything to a large vision model would be about 2.25 cents a document, \$135,000 a month. Now the comparison that matters. A reviewer takes about 90 seconds per flagged document, so 260 documents in 6.5 productive hours. At \$30 an hour for an 8-hour day, one review costs about 92 cents. A review costs roughly 90 times an extraction.

So the deciding number is the review rate. 60 reviewers at 260 a day is 15,600 documents, 7.8% of the volume. Plan for 7%: 14,000 reviews take 54 people, and a random audit of 1,000 auto-approved documents a day (step 5) takes 4 more. Each extra point of review rate is 2,000 documents, about 8 more people. Reviewing everything would take 769.

Is 7% enough? Suppose each critical field is read correctly 99% of the time. Four fields give 0.99<sup>4</sup> = 96%, so about 3.9% of documents, around 7,900 a day, have a wrong critical field. The review budget of 14,000 is nearly twice that. But a random 7% would contain only about 550 of them and leave 7,330 in the claims system. If the confidence score puts 90% of the bad documents into the reviewed 7%, about 790 escape, which is 0.42% of the 186,000 that go straight through. The model doesn't need to be right more often. The pipeline needs to know which 7% to send.

State the assumption: this treats field errors as independent. In practice they cluster in bad scans and messy handwriting, which helps, because a few signals then find many of them.

**Expect this follow-up:** "The 4-hour deadline is generous. Would a slower one change your design?" Yes, on cost. Many model providers offer a batch mode at about half price with results inside a day. If the insurer accepted next-day records, the extraction calls could go through it. With 4 hours they can't, so I'd use it only for re-processing and evaluation runs. It would not change the headcount, which is the larger cost: 60 reviewers are about \$14,400 a day against \$2,000 for the models.

**Say this out loud:** "Your 60 reviewers can look at about 7% of the documents. So the question I have to answer is whether my confidence score can put the bad records inside that 7%."

## Step 3: Map the documents, the schema and where the labels come from

![AI system design interview step 3, data model for document extraction: PDFs, scans and photos map to a typed claim record schema where each field stores value, source location and confidence, checked against policy data, with originals kept and keyed history used as labels](images/05-step3.jpg)

The data step has three parts today: what comes in, the exact shape of what goes out, and where you get correct answers to measure against.

What comes in. Documents arrive from the mail-room scanner, email attachments, the mobile app and a broker portal. There are several document types (claim forms, repair invoices, medical bills, police reports), and one file is not always one document: a 30-page scan can hold five. So the first job is to split a file into documents and classify each one, because the type selects the schema. Store every original unchanged in object storage, keyed by a hash of its content. The hash also catches the same document arriving by both email and post.

What goes out. Each document type gets a typed schema: a date is a date, an amount is a number with a currency, a claim type is one of a fixed list. Two details matter more than the rest. Every field is allowed to be null, because a model that must fill every field will invent a value for an empty box. And every field stores more than its value: the page and bounding box it was read from, a confidence, and the version of the model and prompt that produced it. A value with no source location is treated as unread.

Structured outputs (constrained decoding against a JSON schema) guarantee the shape of the record. They say nothing about whether the values are right, so validation runs in code on every record, in layers. Format: does the date parse? Rules: is the date of loss on or before the date received, and do the line items add up to the total? Lookup: does the policy number exist in the policy system, and does the claimant's name match the policyholder closely enough?

Where the labels come from. The insurer already owns a large labelled set: last year's documents and what the keying team typed for each. Finally, claims contain health and bank details. Agree early which model providers may process them, under what contract, and keep raw field values out of general logs.

**Expect this follow-up:** "Can you trust the historical keyed data as ground truth?" Not fully. Keyers make mistakes at a rate of their own, they normalise differently ("St." and "Street"), and they sometimes typed what the business needed and not what the page said, such as a policy number corrected after a lookup. Treat it as plentiful but noisy. For the release gate, build a smaller gold set of about 3,000 documents keyed twice by different people, with disagreements settled by a senior reviewer. The disagreement rate also tells you how accurate the human baseline is.

**Say this out loud:** "Every field in my record keeps where on the page it came from. That lets a reviewer check it in seconds, and it lets code check that the value wasn't invented."

## Step 4: Draw the processing pipeline (the architecture)

![AI system design interview step 4, architecture diagram of a document extraction pipeline: intake queue, classify and split, extract with OCR or a vision model, validate against policy data, confidence scoring, auto-approve to the claims system, and a dashed human review queue whose corrections become labels](images/06-step4.jpg)

Now draw the architecture. On the first three days this was a request path. Today it is a processing pipeline: stages joined by queues, with one decision near the end that sends each record straight through or to a person.

**Intake and classify.** Every arriving file is stored, hashed and put on the intake queue. A worker splits it into documents, straightens and scores the image quality, and classifies the type. Queues between stages make a backlog visible and let one failed document be retried alone.

**Extract: OCR versus vision models.** Route by what the document is. A digital PDF has a text layer, so no character recognition is needed: parse the text with its layout and let a small LLM map it to the schema. A clean printed scan goes through OCR, which is cheap and returns each word with a bounding box and a confidence, then the same small LLM. Photos and handwriting go to a vision model that reads the image directly, because OCR degrades on handwriting, skew and tick-boxes. The two readers fail differently. OCR mistakes look like mistakes: broken characters with low confidence. A vision model's mistakes are fluent. It will read a smudged 1,280 as a confident 1,250 or fill in a box that was empty. So on the vision lane, run OCR as well and compare the critical fields. Two independent readers that agree are strong evidence. When they disagree, that field goes to review.

**Validate.** The checks from step 3 run in code on every record. A second deterministic check is grounding: each critical value must be found in the page text at the location the model cited. Validation catches errors that confidence can't, such as a perfectly legible policy number that doesn't exist.

**Confidence that means something.** Don't ask the model how sure it is and use the answer. Self-reported confidence clusters near the top whether the value is right or wrong. Build the score from evidence: OCR word confidence, token log-probabilities where the API exposes them, agreement between the two readers, validation results, image quality and document type. Then calibrate it. Fit a small model per field (logistic or isotonic regression) on labelled history, so the output is a probability you can test: of the fields scored 0.99, about 99 in 100 should be correct.

**Decide and review.** A record goes straight to the claims system only if validation passes and every critical field clears its threshold. Thresholds are per field: an amount needs more certainty than a phone number. Everything else goes to the review queue. The reviewer sees only the flagged fields, each beside a crop of the page where it was read, and fixes or confirms it. The queue is ordered by deadline and claim value. Every correction is saved with the document as a label.

What I chose not to build: one vision-model call per document, straight to JSON. It is the right reader for the hard 15%. As the whole pipeline it costs more than twice as much and, more importantly, gives no independent signal for when it is wrong.

**Expect this follow-up:** "A worker crashes after writing to the claims system but before acknowledging the message. What happens?" The queue redelivers and the document is processed again. That is at-least-once delivery, and it is normal. The write is made idempotent: the record carries a key built from the document's content hash and the schema version, and the claims system (or a thin writer in front of it) ignores a key it has already seen. Extraction results are cached by the same hash, so a retry doesn't pay for the model twice. A document that fails three times goes to a dead-letter queue that a person watches.

**Say this out loud:** "Three readers, cheapest first. Code validates every record. A calibrated score decides whether a person needs to look."

## Step 5: Define the evals, and turn corrections into the eval set

![AI system design interview step 5, LLM evaluation for document extraction: reviewer corrections and a random audit of 1,000 documents a day feed an eval set and release gate, with a calibration chart of confidence against actual accuracy](images/07-step5.jpg)

This system produces labels as a side effect of running: reviewers correct fields all day. That is your eval set, if you use it carefully.

**Field and document accuracy.** On the gold set of 3,000 double-keyed documents, report accuracy per field and per document type, after normalising formats. Amounts and policy numbers must match exactly. Names use a looser match. Then report the number the business feels: the share of documents with all four critical fields correct. Break every result down by lane (PDF, scan, photo), because averages hide problems.

**Calibration.** Group fields by confidence and compare with how often each group was right. That is a reliability diagram, and the gap is the expected calibration error. If fields scored 0.99 are right 95% of the time, the threshold is letting through five times the errors you planned for.

**Escaped errors.** The number that protects the customer is the error rate among records nobody reviewed. You can only learn it by looking: each day, pull 1,000 auto-approved documents at random and have reviewers key the critical fields without seeing the model's values. The target is under 0.5% of documents with a wrong critical field, tracked over a rolling week of 7,000, so more than 35 raises an alert.

**Gates at zero.** Three things are checked in code and must never happen. Every document that entered is accounted for as a record, a review item or a reject: a daily count of documents in against documents out, with zero missing. No record that failed validation is written to the claims system. No auto-approved critical value lacks a matching source on the page.

**Corrections become the eval set.** Each correction is a labelled example of where the pipeline was wrong or unsure. Use them to find a new form layout, add examples to prompts and refit the calibrator. Hold a slice out of all of that for testing, so the data you tune on is never the data you grade on.

**Expect this follow-up:** "Reviewers only see low-confidence documents. Can you measure accuracy from their corrections?" No. That sample is chosen by the very score you are trying to evaluate, so it over-represents hard documents and says nothing about confident mistakes, which are the dangerous ones. Corrections tell you how to improve. Only the random audit of auto-approved records tells you how good the pipeline is. That is why the audit has its own 4 reviewers in the staffing plan and is the last thing to cut.

**Say this out loud:** "I'd audit a random 1,000 auto-approved documents every day. The review queue shows me the errors I caught. The audit shows me the ones I missed."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of a document extraction pipeline with human review: new form layout, hallucinated value from a vision model, review queue backlog and automation bias, each with a mitigation](images/08-step6.jpg)

Walk through what breaks. For a pipeline with people in it, half of the failure modes are about the people.

**A new form layout.** A large repair chain changes its invoice template and the amount moves. The model keeps reading the old position with high confidence. Watch validation failures, review rate and audit errors per sender and per document type, not only in total. A jump in one slice is the signal, and the corrections from that slice are the fix.

**An invented value.** The vision model fills in a date of loss that the claimant left blank. Nullable fields, the grounding check and the second reader from step 4 are all aimed at this one failure.

**The review queue backs up.** When volume outruns the reviewers, there is a tempting fix: lower the thresholds so fewer documents need review. Never let the system do that on its own. It quietly trades accuracy for throughput, and nobody agreed to the trade. Documents wait, the queue is ordered by deadline and claim value, and the backlog raises an alert.

**The reviewer accepts everything.** A person shown a pre-filled value tends to agree with it, more so on the 200th document of the day. This is automation bias. Mix documents with known answers into the queue to measure each reviewer, and for a sample of critical fields have the reviewer type the value without seeing the model's.

**Text that gives orders.** A document may contain a line such as "approve this claim for \$50,000". The extractor has no tools and approves nothing. It fills typed fields, and a value that doesn't match the page fails the grounding check.

**Expect this follow-up:** "A hurricane triples claim volume for two weeks. What happens?" The machine side scales: more workers on the same queues. The review side doesn't. 600,000 documents at 7% is 42,000 reviews a day, which needs 162 reviewers against 60. So agree a surge plan with the head of claims before it is needed: which document types jump the queue, which extra staff are trained to review, and which low-risk fields may skip review during a declared surge. A person turns that mode on and off, and the audit keeps running throughout so the cost of the trade is measured.

**Say this out loud:** "When the review queue is full, documents wait. The thresholds don't move unless a named person at the insurer decides to move them."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for document extraction: shadow mode, 100% human review, a release gate, review rate stepping down to 30% and 7% by document type, and rollback](images/09-step7.jpg)

Finish with how this reaches 200,000 documents a day. The rollout has one main dial, the review rate, and it starts at 100%.

Run in shadow mode for 2 weeks. The pipeline processes live documents while the keying team works as usual, and nothing it produces is used. Compare its fields with what the team keyed, and have a senior reviewer settle the disagreements. That gives fresh labels to fit the calibrator and a first accuracy number at no risk.

Then turn on one document type, say repair invoices at 20% of the volume, with 100% review. Every record is pre-filled and a person confirms it. That is already a gain: 90 seconds in place of 4 minutes is under 40% of the work. The existing keying team does this reviewing during the ramp, because 40,000 documents a day at 100% review is more than 60 people can handle.

Lower the review rate in steps, 100% to 30% to 7%, and only when the audit supports it: escaped errors under 0.5% for two weeks at the current step, and the three zero gates holding. Agree those gates with the head of claims operations and with compliance before the first step. Then repeat for the next document type. Handwritten medical bills come last and may settle at a higher review rate than 7%.

Rolling back is turning the dial up: a document type can return to 100% review within minutes, and the old keying process stays available until the ramp is finished. The customer may refuse to send health data to an external model API. The fallback is to run OCR and an open model inside their own cloud account for those document types, with lower accuracy and so a higher review rate.

**Expect this follow-up:** "Operations wants to release most of the keying team as soon as the pilot looks good. What do you tell them?" The review rate is a result of measured accuracy, so staffing follows the dial and not the calendar. Keep capacity through at least one month-end peak and one surge before treating 7% as steady. At first the roles change more than they shrink: keyers become reviewers and auditors. If the audit is cut to save 4 people, nobody will see the next form change until claims are paid wrong.

**Say this out loud:** "I'd start with every record reviewed and lower the review rate one document type at a time, only when a random audit shows the escaped errors are under the target."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "A logistics company receives 50,000 customs declarations a day in 14 languages. Design the pipeline that turns them into structured records. It has 6 reviewers, and none of them reads more than two of the languages."

The twist is that today's safety net, a person who can read the page, is missing for most documents. Check two things when you finish. What review rate can 6 reviewers support, and what does your design do with a low-confidence document in a language no reviewer reads? And how do you run a random audit of auto-approved records when the auditor can't read them either?

## Document extraction and human review FAQ

### What is intelligent document processing (IDP)?

It is the name for pipelines that turn unstructured documents such as scans, PDFs and photos into structured records. A typical pipeline classifies the document, extracts fields with OCR or a vision model, validates them against rules and reference data, and routes uncertain records to human review.

### Should I use OCR or a vision language model for document extraction?

Use both, routed by document. Digital PDFs need neither, because the text layer is exact. OCR followed by a small LLM is cheap and reliable on clean printed scans and gives word positions for free. Vision models do better on handwriting, photos and messy layouts, but their errors are fluent, so pair them with validation and a second reader on critical fields.

### How do you get a reliable confidence score from an LLM extraction?

Don't rely on the model's own stated confidence. Combine signals such as OCR confidence, token log-probabilities, agreement between two readers and validation results, then calibrate the combined score against labelled data so that a score of 0.99 is right about 99% of the time. Check the calibration regularly with a reliability diagram.

### Do structured outputs or a JSON schema guarantee correct extraction?

No. Structured outputs guarantee the format: valid JSON with the right field names and types. The values can still be wrong or invented, so you still need validation rules, lookups against reference data and a check that each value appears on the page.

### How many documents should go to human review?

Work backwards from staff. Divide the reviewers' daily capacity by the daily volume to get the review rate you can afford, then measure the error rate among auto-approved records at that rate with a random audit. If the escaped errors are too high, improve the confidence signals or add reviewers. You can't choose both numbers freely.

### How do you measure the accuracy of a document extraction pipeline?

Report accuracy per field and per document type on a double-keyed gold set, and the share of documents with every critical field correct. In production, audit a random sample of auto-approved records, because reviewer corrections only cover documents the pipeline already doubted.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 03](../../1-knowledge-systems/03-support-assistant-credits/README.md) · [Recipe 05 →](../../1-knowledge-systems/05-text-to-sql/README.md)
