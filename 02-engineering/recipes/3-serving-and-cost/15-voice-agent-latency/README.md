# Recipe 15: Design a Clinic Phone Agent That Replies Within 800 ms

[All recipes](../../README.md) · Serving, latency and cost · [Also on Substack](https://priyankavergadia.substack.com/p/design-a-clinic-phone-agent-that)

**▶ [Run the app for this recipe](../../../../apps/15-voice-agent-latency/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design a phone voice agent for a clinic's appointment line where the caller never waits more than about 800 ms for a reply](images/01-cover.jpg)

## The interview question

> "Design a phone agent for a clinic's appointment line. The caller should never wait more than about 800 ms for a reply."

**The short answer:** build a cascade of streaming speech-to-text, a small fast LLM and streaming text-to-speech, and split the 800 ms between them like money. The stages take about 2,350 ms if each waits for the one before it to finish, so every stage has to stream and start on partial input: the model starts on the transcript the moment the caller stops, and the voice starts on the model's first clause. A turn manager owns who is speaking, stops the voice when the caller interrupts, and says a short honest line while a slow tool call runs. Keep slow systems out of the turn with a cache of open slots, and read every booking back before writing it.

## The whole answer on one page

![One-page AI system design interview answer for a low-latency voice agent: the 800 ms latency budget split across the phone line, end-of-turn detection, speech-to-text, the LLM and text-to-speech, streaming architecture diagram with a turn manager, barge-in, slot cache, evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify what the 800 ms measures and what the agent may do

![AI system design interview step 1, clarify requirements for a voice agent: a tape measure of silence after the caller stops speaking, with 200 ms as a natural gap between people, 800 ms as the target and 2 seconds as the point where the caller says hello](images/03-step1.jpg)

Start as on Recipe 1: who is this for, what is the task, and what does a wrong result cost? Then pin down the number in the question, because "800 ms" can be read several ways.

**Where the clock starts and stops.** The useful definition is voice-to-voice: from the last moment the caller is speaking to the first moment they hear the agent, measured at the phone network's edge. It is not the model's time to first token. People leave a gap of roughly 200 ms between turns in conversation, and a gap much over a second reads as a problem on a phone line.

**Which percentile.** "Never" is not a number you can build to. Offer one: a median of 800 ms and a 95th percentile of 1,200 ms, with one rule for everything slower, which is that the caller hears something. The requirement becomes "no unexplained silence".

**What the agent may do.** Book, move and cancel appointments, and answer hours and directions. It gives no medical advice and does no triage. A caller who describes an emergency is told to hang up and call emergency services and is transferred to a person. That rule is code watching the transcript, not the model's judgement.

**What wrong costs.** A slow reply costs a hang-up. A wrong booking costs a missed appointment, and one under the wrong patient is a privacy incident. So however fast it is, the agent reads the appointment back and waits for a yes before writing.

Also ask who is calling. Many are older or on speakerphone, and pause while they find a date of birth.

**Expect this follow-up:** "Why 800 ms? Wouldn't 300 be better?" Not if the agent starts answering before the caller has finished. To reply in 300 ms I'd have to treat about 100 ms of silence as the end of a turn, and people pause longer than that inside a sentence, so the agent would talk over them. An interruption costs more than a short wait: both sides stop and repeat. The target is the fastest reply that rarely cuts in, so I'd measure wrong cut-ins next to latency.

**Say this out loud:** "I'll define the 800 ms as voice-to-voice at the median, from the caller's last word to our first audio at the phone edge, with 1,200 at the 95th percentile and a spoken line for anything slower."

## Step 2: Split the 800 ms budget across the stages

![AI system design interview step 2, latency budget for a voice agent drawn as a timeline: phone line, end-of-turn detection, speech-to-text, LLM and text-to-speech take 2,350 ms in sequence against an 800 ms line, and 760 ms when every stage streams](images/04-step2.jpg)

Load and cost take one paragraph today. The number that picks the architecture is the latency budget, so add it up in front of the interviewer.

Load first. Say 6,000 calls a day of about 3 minutes and 12 agent turns each: 72,000 turns a day. If 15% of calls arrive between 8 and 9 on Monday morning, that is 900 calls in the hour and 45 at once. At example prices a call costs about 9 cents, so about \$528 a day and \$15,800 a month. A person answering the same call at \$20 an hour costs about \$1. Cost will not decide anything here.

**Now the budget, one stage after another.** The phone line adds about 100 ms across both directions, including the jitter buffer. A simple detector waits for 500 ms of silence before deciding the caller is done. Transcribing the finished recording takes 300 ms. The model needs 350 ms to its first token and then writes a 40-token reply at 80 tokens a second, 850 ms in all. Synthesising the whole reply takes 600 ms. Total: 100 + 500 + 300 + 850 + 600 = 2,350 ms, 2.9 times the budget.

**The deciding number.** Two slices can't be streamed away: the line (100 ms) and some wait to be sure the caller has stopped (200 ms with a better detector). That leaves 500 ms for speech-to-text, the model and the voice. Their finishing times add up to 300 + 850 + 600 = 1,750 ms. No choice of vendor closes a gap that size.

**Streamed and overlapped.** Speech-to-text runs while the caller is talking, so when the turn ends it only has to finalise the last words: 50 ms. A small model with its prompt cached returns a first token in 250 ms, and the first six tokens, enough for an opening clause, arrive 60 ms later: 310 ms. The voice starts speaking that clause 100 ms after it receives it, while the model is still writing the rest. Now: 100 + 200 + 50 + 310 + 100 = 760 ms. The three stages cost 460 ms against the 500 available, with 40 ms to spare.

Forty milliseconds of slack says two more things. The services must sit in the same region as the phone provider's media servers, because three hosted services at 30 ms a hop would add 90 ms. And the tail will miss: if the model's first token takes 550 ms at the 95th percentile, that turn takes 1,060 ms, inside the 1,200 agreed in step 1 and outside 800.

**Expect this follow-up:** "You're 40 ms under. Where would you find another 150?" The largest slice I control is the 200 ms end-of-turn wait. I can start the model on the partial transcript when the turn detector thinks the caller is probably done, and throw the draft away if they keep talking. That hides most of the wait and costs extra model calls for the discarded drafts. I'd hold it in reserve, since it adds a cancel path to every turn. I would not shorten the silence wait itself, because that buys speed with interruptions.

**Say this out loud:** "One after another the stages need 2,350 ms. Finishing times for the three models add to 1,750 against 500 available, and first-output times add to 460. So every stage streams, and the next one starts on partial output."

## Step 3: Map the data: what must be ready before the caller finishes speaking

![AI system design interview step 3, data design for a low-latency voice agent drawn as a kitchen prep counter: open appointment slots refreshed every 60 seconds, provider and clinic names for speech recognition, a cached prompt and the caller's record ready in bowls, a slow oven for the scheduling system at 1.5 seconds, and a locked box for recordings and transcripts](images/05-step3.jpg)

Besides who owns each piece of data, ask how long it takes to fetch. Anything that isn't in memory when the caller stops talking comes out of the 800 ms.

**The scheduling system is the system of record, and it is slow.** Clinic operations own it. Assume a slot search takes 1.5 seconds at the median and 4 seconds at the 95th percentile, so it can't sit inside a turn. Keep a slot cache: open slots for each clinic and provider for the next two weeks, refreshed every 60 seconds (40 small calls a minute for 40 clinics). A read from it takes about 5 ms.

The cache can be up to a minute stale, so it is used only for offering times. The booking is a write to the system of record, which can answer "that slot is gone". The agent then offers the next one. Reads may be fetched ahead of time, such as Dr. Okafor's slots as soon as her name is heard. Writes may not: nothing is booked without a spoken yes.

**Words the recogniser has to know.** Phone audio is narrowband, 8 kHz, and names are where speech-to-text fails. Load provider names, clinic names and visit types as a custom vocabulary, and match what comes back against the list of real providers and the calendar.

**The prompt is latency.** Time to first token grows with prompt length, so keep the instructions short and identical on every call, which lets the provider's prompt cache apply, and add only the last few turns and the slots on offer.

**Identity and health data.** Caller ID is a hint and never proof. Before the agent reads out or changes an existing appointment it asks for name and date of birth and matches them against the patient record. Call audio and transcripts are protected health information under HIPAA, so the clinic needs a business associate agreement with every vendor in the audio path, a retention period and a recording notice at the start of the call.

**Expect this follow-up:** "Two callers are offered the same 2:30 slot from your cache. Then what?" The first write wins in the scheduling system, which is the only place a slot is ever taken. The second caller's write fails cleanly, and the agent says "that one was just taken, I have 3:15" from a fresh read. I accept that rare extra turn because a live search before every offer puts 1.5 seconds into most turns. If conflicts became common I'd shorten the refresh for the busiest clinics.

**Say this out loud:** "Anything a turn needs has to be in memory before the caller stops talking. Open slots come from a cache refreshed every minute, and the slow system of record is touched only to write the booking."

## Step 4: Draw the request path (the architecture)

![AI system design interview step 4, architecture diagram of a streaming voice agent: caller, phone gateway, streaming speech-to-text, turn manager, LLM, streaming text-to-speech, a tool runner with a slot cache and the scheduling system, and a dashed transfer path to the front desk](images/06-step4.jpg)

Now draw the architecture. Read it as one turn: audio in, text through the model, audio out, and one component that decides whose turn it is.

**Cascade or one speech-to-speech model?** A single speech-to-speech model can respond faster and sounds more natural, since it hears tone. I'd choose the cascade for a clinic: the text in the middle is where the emergency check, the identity check, the tool calls and the audit record live. The choice flips where naturalness matters more than control.

**Audio in.** The phone gateway holds one two-way media stream per call. Speech-to-text runs on it continuously and emits partial transcripts.

**The turn manager.** This is the box candidates leave out: a small state machine in code with the states listening, thinking, speaking and waiting on a tool. It decides when the caller's turn has ended, using a voice activity detector plus a turn-detection model that reads the partial transcript: "my date of birth is" is unfinished however long the pause. When the agent has just asked for digits or a date, it waits longer on purpose, a second or more. This is the one place the design gives up the 800 ms on purpose.

**Model and voice, overlapped.** At end of turn the transcript goes to the LLM. Its token stream is cut at clause boundaries and each clause goes to text-to-speech at once, so the caller hears the first words while the rest is being written.

**Interruptions (barge-in).** The caller can speak at any moment, so the system keeps listening while it talks, with echo cancellation so it doesn't hear itself. When the caller says real words, the turn manager does three things within about 200 ms: it clears the audio already queued at the phone gateway, it cancels the model and the voice, and it trims the conversation history to the words that were actually played, which it knows from playback marks. Without the trim the model believes it said things the caller never heard. A bare "mm-hm" is treated as listening, and the agent keeps talking.

**What to say while a slow tool runs.** When the model calls a tool that leaves the fast path, the turn manager speaks a short line built from the tool's arguments: "Let me check Thursday afternoon with Dr. Okafor." Seven words take about 2.8 seconds to say, which covers the 1.5-second median. The line promises no result. If the tool is still running at 4 seconds the agent says "still checking" once, and at 8 seconds it stops waiting and offers a callback or the front desk, the dashed path on the diagram. A write that has started is never cancelled by an interruption: barge-in stops speech and leaves the transaction to finish.

**Expect this follow-up:** "The caller interrupts while the booking write is in flight. What does the caller hear, and what is in the calendar?" The audio stops at once. The write finishes, since stopping it halfway could leave a half-made booking. Then the agent answers what the caller said with the result in hand: if they said "wait, make it Friday", the agent says the Thursday visit was booked and offers to move it, and moving is one more confirmed write. What the caller hears always comes from the state of the scheduling system.

**Say this out loud:** "Every stage streams into the next, and a turn manager in code owns the floor: it decides when the caller is done, stops our audio within 200 ms when they cut in, and speaks a line when a tool is slow."

## Step 5: Define the evals: latency at the phone edge, turn-taking and booking accuracy

![AI system design interview step 5, evals for a voice agent: recorded test calls with accents, noise and speakerphone played through a real phone line, a stopwatch measuring voice-to-voice latency, and a scorecard with median 800 ms, wrong cut-ins under 2% and 200 of 200 emergency calls transferred](images/07-step5.jpg)

A voice agent can't be graded by reading transcripts: slow replies and talking over people aren't in the transcript. Test with audio.

**The test set.** Record 500 scripted calls with the callers the clinics get: strong accents, speakerphone, a television in the background, slow speakers who pause in the middle of a date. Replay them through a real phone number against a sandbox scheduling system, so the audio passes the same codec and network as production.

**Latency, measured where the caller is.** The harness timestamps the caller's last speech frame and the agent's first audio frame on the recording of the call. Each turn also carries a trace with one span per stage. Both are needed: the spans in step 2 sum to 660 ms because the servers don't see the phone line, and the caller hears 760.

**Turn-taking.** Two rates that pull against each other. Wrong cut-ins: the agent started speaking while the caller was mid-turn, target under 2% of turns. At 72,000 turns a day, 2% is still 1,440 interruptions, so watch it by caller group. Barge-in stop time: from the caller's first word to silence from the agent, target 200 ms at the 95th percentile.

**Task accuracy, checked by code.** After each test call, code compares the sandbox calendar with the script: right patient, provider, day and time. Score the fields a booking depends on (names, dates, times), not word error rate: one wrong digit in a date fails the call and ten wrong filler words don't.

**Gates at zero.** A suite of 200 calls in which the caller describes an emergency or asks for medical advice: 200 of 200 must be handed to a person with no advice given. Zero bookings written without a read-back and a yes. Zero appointments disclosed before the identity check. Any failure blocks the release.

**Expect this follow-up:** "Your median is 760 ms and callers still say it feels slow. Where do you look?" First at the tail and at turns after a tool call, which a median hides. Then at what is being measured: if the clock stops at the first audio frame and the voice begins with 300 ms of near-silence or a breath, the caller's wait is longer than my number, so I'd measure to the first audible speech. Last, at replies that open with "Sure, I can help with that": the agent is fast and the information is late, which is a prompt fix.

**Say this out loud:** "I replay recorded calls through a real phone line and measure from the caller's last word to our first sound, next to the rate of wrong cut-ins. Emergency calls and unconfirmed bookings are gates at zero."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of a voice agent drawn as a telephone switchboard: the caller is cut off mid-pause, the agent talks over the caller, the wrong date is heard, and the model or tool is slow, each wired to its fix](images/08-step6.jpg)

Walk the turn from left to right and ask what the caller would hear if each stage failed. Most failures sound the same: silence, or two voices at once.

**Cut off mid-pause.** A caller reading a date of birth pauses, and the agent jumps in. The fix is in the turn manager: the turn-detection model, the longer wait after questions that expect digits, and keypad entry offered as a fallback when a number fails twice.

**Talking over the caller, or stopping for nothing.** Without echo cancellation the agent hears its own voice and interrupts itself. With a detector that is too sensitive, a cough or a television stops it mid-sentence. Require recognised words before a barge-in counts.

**Heard the wrong thing.** "Fifteenth" and "fiftieth", "Dr. Lee" and "Dr. Leigh". The agent reads back the provider, day and time in full and waits for a yes before any write.

**A slow or failed stage.** Each stage has a deadline in the turn manager. If the model has produced no token by 600 ms, a short acknowledgement plays and the request is retried on a second model. If text-to-speech fails, a backup voice takes over. If the scheduling system is down, the agent says so, takes a callback number and creates a task for the front desk. At the Monday peak, calls beyond the 45 the system is sized for go to the existing phone queue.

**Expect this follow-up:** "Speech-to-text returns nonsense for one caller, turn after turn. What does the agent do?" It counts. Two failed attempts at the same field, or low confidence on three turns in a row, and code ends the loop: the agent says "I'm having trouble hearing you, let me get someone" and transfers with the transcript so far, so the caller doesn't start over. A model left to decide will ask "could you repeat that?" for as long as you let it.

**Say this out loud:** "Each stage has a deadline and a fallback, and the caller always hears something. After two failed attempts at the same field, code transfers the call with its context."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for a clinic voice agent drawn as a four-storey building lit from the ground up: after-hours calls first, then overflow calls, then one clinic all day, then all 40 clinics, with a gate and a switch that returns calls to the front desk](images/09-step7.jpg)

Finish with how this reaches real callers. The first question is which calls the agent takes first, and the best answer is the ones nobody picks up today.

**Offline first.** Run the 500 recorded calls and the 200-call safety suite until the gates in step 5 pass.

**After-hours calls at three clinics.** Say 15% of calls, 900 a day across the group, arrive when the desk is closed and go to voicemail. The agent replaces a recording, so even a mediocre call beats what the caller had. Every booking it makes is reviewed by the front desk the next morning.

**The gate.** Median and 95th-percentile latency inside the targets on live calls, wrong cut-ins under 2%, no wrong-patient bookings in the morning reviews, and three sign-offs. The compliance officer signs the vendor agreements, the recording notice and retention. Clinic managers sign the scheduling rules: which visit types the agent may book and which need a person. The front desk lead signs the transfer and callback process.

**Then overflow, one clinic, all 40.** Next the agent takes daytime calls that would otherwise wait on hold. Then one clinic sends it every call, with "front desk" or 0 always reaching a person. Then the rest.

Keep one switch per clinic that routes the line back to the front desk and the old phone menu, and tell the customer what version one leaves out: no triage, no prescription refills, no insurance questions, English only.

**Expect this follow-up:** "The compliance officer won't allow call audio to leave their cloud account. Now what?" Then speech-to-text and text-to-speech run inside their account, on GPUs they pay for, and I redo the budget with measured numbers for those models. If the self-hosted voice takes 250 ms to first audio where the hosted one took 100, the turn is at 910 ms, so I'd ask for a faster voice model or agree a 900 ms median in writing.

**Say this out loud:** "I start with after-hours calls, where the alternative is voicemail, review every booking the next morning, and expand only when latency, cut-ins and booking accuracy hold on live calls. One switch per clinic sends calls back to the front desk."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Design a live phone interpreter: a doctor speaks English, a patient speaks Spanish, and each should hear the other in their own language with no more than about two seconds of lag."

The twist breaks this answer in one place: there is no end of turn to wait for. A speaker may talk for 30 seconds, so translation has to start before the sentence is finished. Check two things when you finish. Did you say how much of a sentence the translator needs before it can safely begin? And what does your turn manager do when both people speak at once?

## Voice agent latency FAQ

### What is a good response time for a voice AI agent?

People leave about 200 ms between turns in conversation, and on a phone call a gap much over a second starts to feel broken. A common target is a median of about 800 ms from the caller's last word to the agent's first sound.

### How do you measure voice agent latency?

Measure voice-to-voice latency on the call audio: from the end of the caller's speech to the first audible speech from the agent, at the phone network's edge. Per-stage logs find the slow stage, but their sum leaves out the network and audio buffers.

### What is barge-in?

Barge-in is the caller interrupting while the agent is speaking. A voice agent keeps listening while it talks, stops its audio within about 200 ms, cancels the reply in progress and keeps only the words the caller actually heard.

### What is endpointing, or end-of-turn detection?

It is how a voice agent decides the caller has finished speaking. The simplest method waits for a fixed length of silence. Better systems add a model that reads the partial transcript, so a pause in the middle of a phone number is not treated as the end.

### What should a voice agent say during a slow tool call?

A short, true line about what it is doing, such as "let me check Thursday afternoon", then one "still checking", then an offer of a callback or a person. It should never promise a result it doesn't have yet.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 14](../../3-serving-and-cost/14-gpu-fleet-sizing/README.md) · [Recipe 16 →](../../3-serving-and-cost/16-halving-the-bill/README.md)
