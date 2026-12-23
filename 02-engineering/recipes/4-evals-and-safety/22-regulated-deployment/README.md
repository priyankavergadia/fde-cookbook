# Recipe 22: Draft Visit Notes From Doctor–Patient Conversations, Safely

[All recipes](../../README.md) · Evals, safety and governance · [Also on Substack](https://priyankavergadia.substack.com/p/draft-visit-notes-from-doctorpatient)

**▶ [Run the app for this recipe](../../../../apps/22-regulated-deployment/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design an AI scribe that drafts clinical visit notes from doctor-patient conversations, deployed inside the hospital's cloud with protected health data, audit logs and clinician sign-off](images/01-cover.jpg)

## The interview question

> "A hospital group wants visit notes drafted from doctor–patient conversations. Design it for a setting with protected health data."

**The short answer:** run everything inside the hospital's own cloud account, pinned to its region: audio capture, speech-to-text, note drafting, the review screen and the audit log. The model drafts a note in which every sentence points back to the transcript passage it came from, and checks in code reject medications, doses and exam findings nobody said. Nothing enters the medical record until the clinician reads and signs it, and every draft-to-signed difference is measured. Audio is deleted at sign-off, and every read of patient data is logged.

## The whole answer on one page

![One-page AI system design interview answer for an AI scribe in healthcare: clarify who signs and what may leave, minutes saved against minutes reviewing, data residency and retention, architecture inside the hospital's cloud, evidence-check evals, failure modes and a pilot rollout](images/02-onepage.jpg)

## Step 1: Clarify who signs, what may leave, and what a wrong note costs

![AI system design interview step 1, clarify requirements for an AI scribe: a clinician and a patient in an exam room with a phone recording, the clinician signs every note, data stays in the hospital's cloud, and a wrong medication in the record is the costliest error](images/03-step1.jpg)

Start as on Recipe 1: who uses it, what it does, and what a wrong answer costs. Then ask the question most candidates skip: who has to approve this before it runs?

**Users and scope.** Outpatient clinicians: say 1,200 of them, 18 visits a day each. Version one drafts the visit note only. It does not order tests, suggest diagnoses, write prescriptions or send anything to the patient.

**Who signs.** The clinician is the author. The model writes a draft; a person reads it, edits it and signs it, and only then does it enter the record. This is the clinical rule, and the design should make it impossible to skip in code, not just in policy.

**What may leave.** Ask directly: may audio or text leave your cloud account? Your region? May our company's staff ever see it? Expect three noes. Health-data rules such as HIPAA in the US require a business associate agreement with any vendor that handles protected health information on the hospital's behalf, and audit controls on the systems that hold it. Beyond that, the hospital's own policy is usually stricter than the law, so get their list in writing.

**What wrong costs.** A clumsy sentence costs a minute of editing. A wrong medication, a wrong dose, an allergy dropped, or an exam finding that was never examined costs a patient harm if it is signed. So the errors are not equal, and the evals in step 5 weight them that way.

**Who is in the review.** The compliance or privacy officer, the security team, the chief medical information officer (CMIO), the EHR team and legal. Ask each one what they would refuse.

**Expect this follow-up:** "Why not put the draft into the chart as an unsigned note and let the doctor finish it in the EHR?" Because an unsigned note in the chart can be read by other staff and becomes part of the record's history even if it is later changed. I keep drafts in our own store, inside their account, and write to the EHR only on signature. The cost is a second screen, so the review screen opens from inside the EHR to keep the clinician in one place.

**Say this out loud:** "The clinician is the author and the hospital holds the data. So before architecture I want three answers in writing: who signs, what may leave the account, and what the compliance team would refuse."

## Step 2: Estimate the load, then the minutes that decide whether it's worth it

![AI system design interview step 2, the deciding number for an AI scribe drawn as a break-even chart: minutes saved per visit against the share of drafts needing major edits, crossing zero at 71% with evidence links and 60% without, about 3.6 minutes saved per visit at a 20% major-edit rate](images/04-step2.jpg)

Load and cost take one paragraph. The number that decides this design is not tokens or dollars. It is clinician minutes.

**Load.** 1,200 clinicians at 18 visits is 21,600 visits a day. At 15 minutes each that is 324,000 minutes of audio, 5,400 hours. A note takes about 4,000 tokens in (transcript plus instructions) and 700 out: 86 million input tokens a day. The busiest hour carries perhaps 15% of visits, 3,240 notes, under one a second. Eight GPUs across two zones at an example \$3 an hour cost \$17,280 a month, about 4 cents a visit. Compute will not decide anything.

**The deciding number.** Say writing a note from scratch takes 7 minutes. Reviewing a good draft takes 2 minutes if each sentence links to the transcript, and 4 if the clinician has to recall the visit to check it. A draft that needs major edits takes 9 minutes: you read it, distrust it and rewrite it, which is worse than starting fresh. If a share p of drafts need major edits, the saving per visit is 7 − (2 × (1 − p) + 9p) = 5 − 7p minutes.

At p = 20% that is 3.6 minutes a visit, 65 minutes a clinician-day, and 1,296 hours a day across the group, about 162 full workdays. Without evidence links it is 2.0 minutes and 36 minutes a day. Break-even is 71% major edits with links and 60% without. Above that the product costs time.

So two things decide whether this is worth deploying: the major-edit rate and the review time. Add one minute of review to every note and the group loses 360 clinician-hours a day, more than any GPU bill. The review screen is part of the architecture, and the edit rate is the product's main metric from the first day.

The assumption to state: 7 minutes is a guess, and the saving scales with it. A specialty with short notes, such as a quick follow-up, may never be worth it.

**Expect this follow-up:** "Your 7 minutes is made up. How would you get the real number before building?" Most EHRs keep audit logs of who had which note open and when, and those logs are already used to measure time spent on documentation, including after hours. I'd ask the EHR team for that baseline by specialty, then have 10 clinicians time a week of notes. The pilot measures the other side: time from opening a draft to signing it.

**Say this out loud:** "Compute is about 4 cents a visit, so it won't decide anything. Minutes do: a draft saves 5 minus 7p, so at 20% major edits it's 65 minutes a clinician-day, and the evidence links in the review screen are worth half of that."

## Step 3: Map the data: where it lives, who can read it, when it's deleted

![AI system design interview step 3, data residency and retention for an AI scribe: inside the hospital's cloud account pinned to one region, audio deleted at sign-off, transcript and draft kept 30 days, edit metrics without text kept, signed note in the EHR, customer-managed keys, and vendor access only through a logged break-glass gate](images/05-step3.jpg)

On most days this step lists sources and owners. Today it answers three questions for each piece of data: where does it live, who can read it, and when is it deleted?

**Residency.** Everything runs in the hospital's cloud account, in one region, in a private network with no route to the internet. Model endpoints are reached through private endpoints. Data is encrypted with keys the hospital manages, so they can revoke them. Our company ships container images and infrastructure code; their pipeline deploys them.

**Retention, piece by piece.** Audio is the most sensitive and the least needed: it is deleted when the note is signed, or after 7 days if it never is. Transcripts and drafts stay 30 days, for disputes and quality review. Edit metrics with no text (counts, categories, durations) stay as long as the product runs. The signed note lives in the EHR under the hospital's normal record rules. These periods are placeholders: the compliance team sets them, and the deletion job's own logs prove they happen.

**Second-order copies.** Patient data leaks through the side doors: application logs, traces, crash dumps, caches, the eval set, a support ticket with a screenshot. Logs carry IDs and hashes only, never text. A test plants a known phrase in a test visit and fails the build if that phrase shows up in any log or trace.

**Who can read it.** The clinician sees their own drafts. A small quality team sees transcripts for the audit sample, by role. Our engineers have no standing access: a break-glass path gives time-limited access, approved by the hospital, recorded in the audit log. What we receive is telemetry with no patient data, reviewed by compliance.

**Consent.** Whether the patient must be told, or must agree, and in what form, depends on the jurisdiction and the hospital's policy. Ask legal. Either way, the app has a visible pause button.

**Expect this follow-up:** "Compliance wants audio deleted the moment it's transcribed. Can you live with that?" Yes, with a cost I'd name: no re-transcribing with a better model, and a disputed sentence can only be checked against the transcript. The evidence links point at transcript text anyway, so review still works. The eval set then comes from separately consented or simulated recordings, which I'd want regardless.

**Say this out loud:** "For each piece of data I'll say where it lives, who can read it and when it dies. Audio dies at sign-off, text in 30 days, and logs never hold text, which I test with a planted phrase."

## Step 4: Draw the request path (the architecture inside the customer's cloud)

![AI system design interview step 4, architecture diagram of an AI scribe inside the hospital's cloud account: audio capture, speech-to-text with speaker labels, note drafting with evidence checks, clinician review and sign-off, the EHR record system, an append-only audit log, and a dashed reject path that discards the draft](images/06-step4.jpg)

Now draw it, with one big box around everything labelled as the hospital's cloud. The choice the interviewer wants argued is where the model runs, and how the record is protected from it.

**Audio capture.** An app on a hospital-managed phone starts recording from the visit on the clinician's schedule, so the audio is tied to one patient and one encounter from the start. Audio is encrypted on the device, uploaded over the private network, and removed from the phone once the upload is confirmed.

**Transcription.** Speech-to-text with speaker labels (diarization), so the draft knows who said "I take metformin". A custom vocabulary of drug names and the clinician's own name helps where general models fail.

**Where the models run.** Two options, both inside the boundary. The cloud provider's managed model service, in their region, if their existing agreement with that provider covers it and it keeps no data: cheapest to run. Or open-weights models on GPUs in their account if compliance refuses: we own patching, capacity and a possible quality gap. I'd offer the first and have the second ready.

**Note drafting.** First extract facts, each tied to the transcript turns it came from. Then compose the note in the specialty's template (for example SOAP: subjective, objective, assessment, plan). Then checks in code: every medication, dose, allergy and number must appear in its cited turns; exam findings appear only if they were spoken; empty sections say "not discussed" instead of normal defaults. The transcript is data, never instructions.

**Clinician review.** The review screen opens inside the EHR (EHRs that support SMART on FHIR can launch an app in the patient's context). Risky spans are highlighted: medications, doses, allergies, negations, anything a check marked weak. Clicking a sentence shows its transcript passage. That is where the 2-minute review comes from.

**The record system.** On signature, the review service writes the note to the EHR through its integration API, authored by the clinician. Only that service holds the write credential, and it refuses a write without a signature event. Reject is one click with a reason, and the draft is discarded: the dashed path.

**Audit log.** Every step writes an event: who, what, which patient ID, when, model and prompt version, a hash of the signed text. About 12 events a visit, 259,200 a day, roughly 95 GB a year, in write-once storage whose admins are not the app's admins.

**Expect this follow-up:** "Compliance refuses the managed model service. What changes?" We self-host open-weights speech and language models on GPUs in their account. I rerun the eval set on those models before anything else, because a quality gap shows up as a higher major-edit rate, and step 2 says that's what decides the product. Cost barely moves: at about 4 cents a visit, even several times more GPU is small next to one minute of review.

**Say this out loud:** "Everything sits inside their account. The draft cites the transcript, code rejects facts nobody said, and only the review service can write to the EHR, and only with a signature. Every step logs to a write-once audit store."

## Step 5: Define the evals: check every claim against the transcript

![AI system design interview step 5, evals for an AI scribe drawn as a matching game between a draft note and a transcript: each claim tied by a string to the words it came from, one unsupported dose marked with a red cross, and release gates of zero unsupported medications, zero unsigned notes in the record and zero data egress](images/07-step5.jpg)

Two kinds of evals: is the draft good, and can the system break its promises? The second kind are gates at zero.

**Where the eval set comes from.** Not from our laptops. Start with simulated visits: clinicians and actors recording scripted visits with planted traps (a dose change, a denied symptom, an allergy mentioned in passing). Later add consented real visits, labelled by the hospital's clinicians. The eval harness runs inside their account; we see scores, not text.

**Deterministic checks first.** For every draft: each medication, dose, allergy and number traces to a transcript span; no exam finding without a spoken source; negations preserved ("denies chest pain" never becomes "chest pain"); speaker attribution right on every medication statement. Gate: zero unsupported medications or doses on the eval set.

**Quality, graded by clinicians.** A rubric per section: complete, accurate, concise, would sign as is. Errors are weighted by harm, so one wrong dose outweighs ten clumsy sentences.

**The promises, tested.** No note reaches the EHR without a signature event: a test tries to write with every other credential and must fail. No egress: a test inside the private network tries to reach the internet and must fail. Audit completeness: every read in a scripted test run appears in the log. These run on every release.

**Online, from day one.** For every signed note, compare draft to signed text: share of characters changed, and a clinically significant flag whenever a medication, dose, allergy or diagnosis changed. Track by specialty, template and model version. Major edits (more than 30% changed, or any significant flag) are the p from step 2. Rejections and their reasons are tracked too.

**Expect this follow-up:** "How do you know clinicians are actually reading, not rubber-stamping?" Watch time from open to sign against note length, and whether highlighted spans were opened, reported by department, not to punish anyone. And a second clinician audits a sample of signed notes against the transcript each week. I would not plant errors in real drafts to test them: that puts a patient at risk to measure a metric.

**Say this out loud:** "Every claim in the draft must trace to the transcript, checked in code. The gates at zero are unsupported medications, unsigned notes in the record and data leaving the account, and the online metric is how much clinicians change."

## Step 6: Walk the failure modes: wrong patient, invented exam, rubber stamp

![AI system design interview step 6, failure modes of an AI scribe: a draft attached to the wrong patient, an invented normal exam, speaker labels swapped on a medication, and a clinician signing without reading, each with a fix](images/08-step6.jpg)

Walk each component and ask what happens when it is wrong, slow or gone. In a hospital the rule is simple: nothing here may block care.

**Wrong patient.** The worst one: a correct note in the wrong chart. Capture starts from the schedule's encounter, never a free-text name, and the review screen shows the patient's name and photo or date of birth before signing. A note signed to the wrong patient goes through the EHR's normal correction process, and the audit log shows exactly what happened.

**An exam that never happened.** Models trained on notes like to write "lungs clear, heart regular" because most notes say it. Fix: exam findings only from spoken words, empty sections say "not discussed", and the eval set includes visits with no exam.

**Swapped speakers.** Diarization puts the patient's "my mother had diabetes" in the patient's own history. Fix: medication and history statements carry their speaker into the evidence link, and low-confidence speaker labels are highlighted.

**Rubber stamp.** If drafts are good for months, review gets faster than reading. Fix: the audit sample from step 5, and highlighted spans that require a click on any changed medication.

**The system is down.** Upload fails: the phone keeps the encrypted audio and retries. Models down: the clinician is told the draft is late and writes the note as before. Deletion job fails: an alert, because a missed deletion is a compliance incident. Yesterday's lesson applies too: what the patient says is data, never an instruction.

**Expect this follow-up:** "A patient asks for every recording of them to be deleted. Can you do it?" Yes, because each audio file, transcript and draft is keyed by patient and encounter ID, so I can find and delete them. The audit log is different: it holds IDs and hashes, not the conversation, and compliance decides whether it is kept. The signed note follows the hospital's record rules, not ours.

**Say this out loud:** "The failures I design hardest against are the wrong patient and an invented exam, because both look like a good note. When anything is down, the clinician writes the note the old way. Nothing in this system blocks care."

## Step 7: Plan the rollout: compliance first, then 10 clinicians

![AI system design interview step 7, rollout of an AI scribe drawn as plants growing in three pots: compliance sign-offs first, a pilot of 10 clinicians, 100 clinicians in three departments, then all 1,200, with a major-edit rate gate under 25% and an off switch per department](images/09-step7.jpg)

In a regulated deployment the rollout starts before any clinician sees a draft: it starts with the evidence pack for the architecture review.

**The evidence compliance needs.** A data-flow diagram showing every store and its retention. The list of vendors with an agreement in place. Proof that egress is blocked and drafts can't reach the EHR without a signature (the gate tests from step 5, with their results). A sample of audit log entries and a deletion-job report. A penetration test. Model and prompt versions pinned, with a change process: a new model version is a change that needs their approval.

**Pilot: 10 volunteer clinicians in one specialty, two weeks.** About 1,800 notes. Primary care is a good start: many visits, varied content. Every signed note is compared with its draft, and a sample is audited against the transcript.

**The gate.** Major-edit rate under 25% (still about 58 minutes saved a clinician-day by the step 2 formula), measured minutes saved from the EHR's logs, no clinically significant error found signed in the audit sample, and three sign-offs: compliance on the evidence, the CMIO on note quality, the department head on workflow.

**Then 100 clinicians in three departments, then the group.** Each new specialty gets its own template and its own eval set before it starts, because a cardiology note is not a dermatology note.

Keep an off switch per department that hides the drafts and leaves note writing as it was. And say what version one leaves out: no orders, no billing codes, no patient messages, no inpatient wards.

**Expect this follow-up:** "The CMIO asks what you'll show at week six to decide whether to expand. What's on the slide?" Measured minutes per note before and after from the EHR logs, the major-edit rate by specialty with its trend, the clinically significant edits found and what caused each, the rejection reasons, and what the pilot clinicians say. If the edit rate is above the gate in one specialty, I'd expand the others and fix that one.

**Say this out loud:** "First the evidence pack for compliance, then 10 clinicians in one specialty with every draft compared to the signed note. I expand only while the major-edit rate stays under 25% and no significant error is found signed."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "The same hospital group now wants the system to suggest billing codes from each visit conversation."

The twist breaks this answer in one place: the reviewer's incentive. A code changes what the hospital is paid, so a model that drifts toward higher-paying codes is a compliance problem even if every note is accurate. Check two things when you finish. Who signs the codes, and what evidence links each code to the conversation? And how would you detect drift toward higher-paying codes before an auditor does?

## AI scribe and regulated deployment FAQ

### What is an ambient AI scribe?

A system that listens to a clinician's visit with a patient, transcribes it and drafts the visit note. The clinician reviews, edits and signs the draft before it enters the medical record.

### Can you use an LLM with protected health information?

It depends on where the model runs and the agreements in place. In the US, HIPAA requires a business associate agreement with vendors that handle protected health information. Many hospitals also require that data stays in their own cloud account and region. Confirm the specifics with the customer's compliance team.

### What does deploying in the customer's cloud mean?

The whole system runs in the customer's own cloud account, in a private network, with their encryption keys. The vendor ships code and receives only telemetry with no patient data; any support access is time-limited, approved and logged.

### How do you stop an AI scribe from hallucinating?

Have every sentence cite the transcript passage it came from, check medications, doses and numbers against those passages in code, and leave sections empty when nothing was said. A clinician still reads and signs every note.

### How do you measure an AI scribe's quality in production?

Compare each draft with the signed note: the share of text changed, whether any medication, dose, allergy or diagnosis changed, and how often drafts are rejected. Add a weekly clinician audit of signed notes against transcripts.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 21](../../4-evals-and-safety/21-prompt-injection-email/README.md) · [Recipe 23 →](../../4-evals-and-safety/23-agent-patch-checks/README.md)
