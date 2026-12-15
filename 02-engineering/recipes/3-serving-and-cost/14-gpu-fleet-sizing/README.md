# Recipe 14: Serve an Open-Weights Model at 2,000 Requests per Second: How Many GPUs?

[All recipes](../../README.md) · Serving, latency and cost · [Also on Substack](https://priyankavergadia.substack.com/p/serve-an-open-weights-model-at-2000)

**▶ [Run the app for this recipe](../../../../apps/14-gpu-fleet-sizing/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: serve an open-weights LLM at 2,000 requests per second with p95 time to first token under 500 ms, how many GPUs and how to run them](images/01-cover.jpg)

## The interview question

> "You must serve an open-weights model at 2,000 requests per second with a p95 time to first token under 500 ms. How many GPUs, and how do you run them?"

**The short answer:** turn requests into tokens, and turn tokens into GPU-seconds. With this post's assumptions one request costs 0.15 GPU-seconds, so a GPU running flat out serves 6.7 requests a second. The first-token limit means you can't run flat out, so plan each GPU at 4 requests a second: 500 GPUs at peak. Run one model server per GPU with continuous batching, route to the server with the least work in flight, refuse work quickly when full, and autoscale on queue wait with a buffer sized by how long a new GPU takes to start.

## The whole answer on one page

![One-page AI system design interview answer for sizing a self-hosted LLM inference fleet: clarify, tokens-per-second and GPU count arithmetic, KV cache memory, serving architecture diagram with continuous batching and autoscaler, load-test evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify the four numbers hiding in the question

![AI system design interview step 1, clarify requirements for LLM serving: peak versus average requests per second, tokens in and out per request, where time to first token is measured, and what happens when the GPU fleet is full](images/03-step1.jpg)

Start the same way as Recipe 1: who is this for, what is the task, and what does a miss cost? The question gives two numbers and the answer needs four more.

**Is 2,000 the peak or the average?** A fleet is sized for the peak and paid for by the average. Assume 2,000 requests a second is the daily peak, the night runs at a quarter of that, and the steepest part of the morning grows 4% a minute.

**How big is a request?** GPUs do work per token. A request with a 200-token prompt and one with 8,000 tokens are different loads. Assume 1,000 prompt tokens and 200 output tokens on average, and ask for the 95th percentile of both.

**Where is the 500 ms measured?** Time to first token (TTFT) is the wait from sending the request to the first streamed token. Assume it is measured at the edge of your service, for 95% of requests in each 5-minute window at peak. Then ask about the stream after that: assume a reader needs at least 20 tokens a second.

**Which model, on what hardware, and may we change it?** Assume an 8-billion-parameter model served at 16-bit precision on GPUs with 80 GB of memory. Ask whether a quantized version is allowed if it passes the quality evals.

**What happens when the fleet is full?** Propose it: a fast "busy" reply to low-priority traffic beats a slow answer for everyone. Ask whether any traffic may spill over to a hosted API. If the reason for self-hosting is data rules, the answer is no, and the design has to hold without it.

**Expect this follow-up:** "Why does it matter whether it's p95 or the average? Just meet 500 ms." An average under 500 ms can hide one request in ten waiting three seconds. A p95 limit is set by the busiest moments on the busiest GPUs. So the average decides how many GPUs do the work, and the p95 decides how much room each one keeps free.

**Say this out loud:** "Before I count GPUs I need four things: is 2,000 the peak, how many tokens go in and out, where the 500 ms is measured, and what we do when we're full. I'll assume 1,000 in and 200 out, and tell you how the answer moves if that's wrong."

## Step 2: Estimate tokens per second, GPU-seconds per request and the GPU count

![AI system design interview step 2, GPU capacity estimation for LLM inference: tokens per second arithmetic showing 10 requests per second per GPU from output tokens only, 6.7 with prefill, 4 with headroom, and 500 GPUs for 2,000 requests per second](images/04-step2.jpg)

This is the step the question is really about. Do it in three passes, and say what each pass adds.

**Load in tokens.** 2,000 requests a second is 2 million prompt tokens and 400,000 output tokens a second.

**What one GPU does.** A model server works in two phases. Prefill reads the whole prompt in one pass, which is fast per token. Decode then writes one token per step for every sequence in the batch. With continuous batching the server doesn't wait to fill a batch: after every step, finished sequences leave and waiting ones join. Assume your load test gives a step time of 16 ms plus a quarter of a millisecond per sequence. Then 16 sequences get 50 tokens a second each (800 in total), 64 get 31 each (2,000 in total), and 128 get 21 each (2,667 in total). Bigger batches raise the total and slow every reader. Cap the batch at 64: going to 128 buys only 33% more throughput and leaves each stream at the 20-a-second floor with nothing spare.

**Pass one, the naive count.** 2,000 output tokens a second over 200 per request is 10 requests a second per GPU: 200 GPUs.

**Pass two, add the prompt.** Assume prefill runs at 20,000 tokens a second. A request then costs 1,000 / 20,000 = 0.05 GPU-seconds to read and 200 / 2,000 = 0.10 to write: 0.15 GPU-seconds. A GPU flat out serves 6.7 requests a second: 300 GPUs.

**Pass three, the first-token limit.** At 6.7 requests a second every slot is taken, so a new request waits for one to free up. Split the 500 ms: 50 for the network and gateway, 250 for prefill (50 ms alone, longer while sharing the GPU with decode steps), 50 for the first step, and only 150 for waiting. Assume the load test shows p95 TTFT crossing the limit at 5 requests a second per GPU. Plan at 4, which is 60% of flat out and 20% below that knee. **2,000 / 4 = 500 GPUs**, 2.5 times the naive count. That is today's deciding number: 4 requests a second per GPU, not 10.

**How it moves.** 400 output tokens instead of 200: about 830 GPUs. A 4,000-token prompt: 1,000 GPUs, and prefill alone takes 200 ms of the budget. A shared 600-token system prompt served from a prefix cache: 400. A quantized model that runs twice as fast: 250. That is why step 1 asked for them.

**Cost.** At an example \$2 per GPU-hour, 500 GPUs all month is \$730,000. Autoscaled to an average of 300 it is \$438,000, about \$0.14 per million tokens against \$1.26 million a month at an example API price of \$0.40. At an average of 50 requests a second the API bill is \$63,000 a month, less than the team that would run the fleet. Self-hosting pays when the GPUs stay busy.

**Expect this follow-up:** "You're leaving 40% of every GPU unused. Why not run at 90%?" A GPU at 60% isn't idle 40% of the time. It runs a smaller batch, about 21 sequences against a cap of 64, and each stream gets faster. The spare slots are what a new request lands in without waiting. At 90% a burst or a few long prompts fills every slot, a queue forms, and p95 TTFT goes from a few hundred milliseconds to seconds. I'd take the real knee from a load test that replays our traffic, and I'd raise the plan to 70%, about 430 GPUs, only if that test and the autoscaler's reaction time support it.

**Say this out loud:** "A request costs 0.15 GPU-seconds, so a GPU does 6.7 a second flat out. To hold the first-token limit I'll plan at 4, which is 500 GPUs at peak. Double the output length and it's about 830, so I'd confirm the token counts first."

## Step 3: Map what fills GPU memory (the KV cache) and the shape of the traffic

![AI system design interview step 3, GPU memory and KV cache sizing for LLM serving: 80 GB of GPU memory split into 16 GB of model weights, 4 GB overhead and 60 GB of KV cache, room for 100 sequences of 1,200 tokens, and a 4,000-token prompt using 3.5 times the space](images/05-step3.jpg)

In a serving question the data is the workload: what the requests look like, and what each one holds in GPU memory while it runs.

**Weights.** 8 billion parameters at 2 bytes each is 16 GB. It fits on one GPU with room to spare, so each GPU runs its own copy of the model and the fleet scales by adding copies.

**The KV cache.** So that each new token doesn't reread everything before it, the server keeps a key and a value for every token, at every layer. Assume 32 layers and a width of 4,096 at 2 bytes: 2 x 32 x 4,096 x 2 bytes is 0.5 MB per token. A 1,200-token sequence holds 600 MB for as long as it runs. Models that use grouped-query attention store several times less, so compute this for the real model.

**The memory budget.** 80 GB minus 16 for weights and 4 for overhead leaves 60 GB, room for 100 average sequences. The batch cap of 64 is reached first, so at these lengths compute is the limit. Now take 4,000-token prompts: each sequence holds 2.1 GB, and only 28 fit. Memory becomes the limit, well below the batch of 64 the arithmetic assumed. Always check which limit you reach first, because it changes with context length.

**The shape of the traffic.** Ask for the distribution of prompt and output lengths, because one 4,000-token request takes the space of 3.5 normal ones. Ask for the daily curve and its steepest minute. Ask how much of each prompt is a shared prefix, such as a system prompt, because its keys and values can be computed once and reused. And ask for priority classes: which traffic is a person waiting, and which is a job that can retry.

**Second-order: the logs.** If the company self-hosts because of data rules, the prompts are the sensitive part. Request logs keep token counts, timings and a request ID, not prompt text.

**Expect this follow-up:** "Memory is full and a long request arrives. What happens?" Without a rule, the server runs out of KV space mid-generation and has to evict a running sequence and recompute it later, which the user sees as a stalled stream. So admission counts tokens. Each request reserves prompt tokens plus its maximum output against the GPU's budget, and the router sends it where that fits. A request that fits nowhere waits in a short queue or gets a "busy" reply. I'd also cap output length per route.

**Say this out loud:** "Each sequence holds about half a megabyte of KV cache per token, so 60 GB fits 100 average sequences. At our lengths compute runs out first. With 4,000-token prompts memory does, at 28 sequences, so I'd admit by tokens, not by request count."

## Step 4: Draw the request path (the serving architecture)

![AI system design interview step 4, LLM inference serving architecture diagram: apps, gateway, router, GPU model servers with continuous batching, streamed tokens, autoscaler, model weights on local disk, and a dashed fast busy reply when the fleet is full](images/06-step4.jpg)

Now draw how a request reaches a GPU and how the fleet changes size. Five boxes in a row, two things underneath, and one dashed path for the moment the fleet is full.

**Gateway.** Yesterday's gateway does the same jobs here: identity, a priority class, and limits per team counted in tokens. It also gives each request a deadline.

**Router.** Round robin is the wrong default, because requests differ in size by 10 times or more and a GPU that drew three long ones is full while its neighbour is idle. Route to the server with the fewest tokens in flight, using each server's own count. Where prompts share a prefix, prefer the server that already holds it, as long as that server has room.

**Model servers.** One per GPU, eight to a node, 63 nodes at peak. Each has a short queue, a scheduler doing continuous batching with a cap of 64 sequences and a token budget for KV memory, and it streams tokens back as they are produced. A long prefill is split into chunks so it can't hold up everyone else's next token. A request that has waited past its deadline is dropped, because nobody is waiting for the answer.

**The dashed path.** When every server's queue is at its limit, the gateway answers at once with "busy, retry in a few seconds", lowest priority first. A request refused in 20 ms can retry. One that waits 10 seconds and then times out has used GPU time and still failed.

**Autoscaler.** GPU utilisation is a poor signal, because it reads near 100% whenever any batch is running. Scale on what the user feels and what causes it: queue wait and sequences in flight per server. Scale up early and down slowly. To remove a server, stop routing to it and let its streams finish, which takes seconds.

**Cold start.** Assume a new GPU takes 8 minutes to serve: 4 for the node, 2 to pull the image and 16 GB of weights, 1.5 to load them into GPU memory and warm up, 0.5 for health checks. Traffic rising 4% a minute grows 37% in that time, so during the ramp the fleet must hold 37% more than it needs right now. At 1,000 requests a second that is 342 GPUs, not 250. Cut the start to 1 minute and the buffer is 4%: 260 GPUs. So the three tools are a schedule (the morning ramp comes every day, so start before it), a buffer sized by ramp rate times start time, and a shorter start: weights already on local disk, nodes kept warm, and restoring a snapshot of a loaded server. My November post on LLM cold starts and GPU checkpoint/restore is the deep dive on that last one.

**Expect this follow-up:** "Why not scale on GPU utilisation or requests per second like any web service?" Utilisation saturates: a server with 5 sequences and one with 60 both read busy. Requests per second ignores size, and 100 long requests can be more load than 400 short ones. Sequences in flight and queue wait measure the thing that is actually limited. I'd set the scale-up trigger well below the knee from step 2, because whatever I add arrives 8 minutes later.

**Say this out loud:** "Gateway, then a router that picks the server with the least in flight, then one model server per GPU doing continuous batching. When we're full we say busy fast. The autoscaler watches queue wait, and its buffer is sized by an 8-minute cold start against a 4%-a-minute ramp."

## Step 5: Define the evals: load tests, and the request that must never hang

![AI system design interview step 5, evals for LLM serving: a load test curve of p95 time to first token against requests per GPU with the knee at 5 and the plan at 4, a ramp replay, a node kill test and zero hung requests](images/07-step5.jpg)

For an infrastructure answer the evals are load tests. They turn every assumption in step 2 into a measurement.

**Find the knee.** On one node, replay recorded traffic with its real mix of lengths and its bursts, and raise the rate in steps. Plot p95 TTFT against requests per GPU. Use an open-loop load generator, one that sends on schedule whether or not earlier requests have come back. A generator that waits for each reply slows down when the server does and hides the queue you are trying to measure. The result replaces the assumed knee at 5.

**Replay the ramp.** Run the steepest recorded morning at 1.5 times speed with the autoscaler on. The target is p95 TTFT under 500 ms in every 5-minute window.

**Kill things.** At peak load, kill one node, which is 8 GPUs and 1.6% of capacity. Streams on it fail, clients retry, and TTFT should be back under the limit within a minute.

**The gate at zero.** Every request ends in one of two ways: tokens, or a clear error within its deadline. Zero requests hang, in every test above. A second gate at zero: send requests carrying unique marker strings at full batch and check in code that no response contains another request's marker.

**Quality.** Any change to the serving stack (a quantized model, a new engine version, a different batch cap) reruns the product's eval set. Compare scores, not exact text, because batching and quantization change the arithmetic slightly.

**Expect this follow-up:** "Your load test passed and production still missed the limit. Why?" The usual causes are in the test's inputs. Synthetic prompts of one length miss the long tail that fills memory. A steady arrival rate misses bursts. A closed-loop generator hides queueing. And a test on one node misses uneven routing across 63. So I'd replay recorded traffic open-loop through the real router, and compare the test's TTFT curve with production's each week.

**Say this out loud:** "I'd find the knee by replaying real traffic open-loop, replay the steepest ramp with autoscaling on, and kill a node at peak. The gate is zero hung requests: every request gets tokens or a clear error inside its deadline."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of a self-hosted GPU inference fleet: retry storm, traffic ramp faster than cold start, long prompts filling KV cache memory, and no GPU capacity available, each with a mitigation](images/08-step6.jpg)

Most of these start as a small overload and grow because of how the rest of the system reacts.

**A retry storm.** The fleet runs a little hot, requests time out, clients retry, and the retries add load. The system can stay stuck there after the first cause is gone. The fixes are in step 4: bounded queues, the fast "busy" reply with a retry-after time, deadlines, and a retry budget at the gateway.

**The ramp beats the cold start.** Traffic grows 37% in the 8 minutes a new GPU needs. Schedule, buffer, faster start.

**Long prompts fill memory.** A new feature starts sending 4,000-token prompts and the fleet fits 28 sequences per GPU where it planned 64. Admission by tokens contains it, and an alert on the length distribution tells you capacity has changed before TTFT does.

**No GPUs to buy.** The autoscaler asks for 50 more and the cloud has none in that zone. Reserve the base load, spread across three zones, and allow a second GPU type that has its own measured knee.

**A zone goes down.** A third of 500 leaves 333 GPUs, which would each have to take 6 requests a second, past the knee. Shed 17% of traffic, lowest priority first, and the rest keeps its first-token limit while replacements start.

**A bad rollout.** A new engine version restarts every server at once and capacity drops to zero for 8 minutes. Roll a few percent at a time, with new servers up before old ones drain.

**Expect this follow-up:** "A GPU is throwing memory errors but its health check still passes. How do you catch it?" A check that only asks "is the process up" will pass on a GPU that returns garbage or runs at a third of its speed. The health check should generate a few tokens from a fixed prompt and compare time and output with what is expected. The router should also eject any server whose tokens a second per stream falls far below its neighbours'. Then drain it and replace the node.

**Say this out loud:** "The one I'd design against first is the retry storm: say busy fast, bound every queue, and drop work that is past its deadline. Then the slow start, long prompts, and the day the cloud has no GPUs left."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for a self-hosted LLM inference fleet: load test on one node of 8 GPUs, reserve GPU capacity with finance sign-off, a gate on p95 time to first token, then 5%, 25% and 100% of traffic with roll back](images/09-step7.jpg)

Finish with how the fleet reaches 2,000 requests a second. Assume the traffic runs on a hosted API today and moves over in stages.

**One node first.** Run the step 5 load tests on 8 GPUs. This replaces every assumed number with a measured one and gives the real fleet size.

**Then the order.** GPUs at this scale are a commitment with a lead time. Finance signs a reservation for the base load, the cloud provider confirms quota in three zones, and security signs off on where prompts are processed and logged. Reserve what the night needs and more, and buy the daily peak on demand where it is available. This is the FDE half of the question: the commitment is the customer's decision, so bring them the cost at 300, 500 and 830 GPUs with the assumption behind each.

**Then traffic.** Shadow first: copy a slice of real requests to the fleet and discard the answers, to check TTFT under real traffic. Then 5%, 25% and 100%, holding each stage through at least one full daily peak. The gate at each stage is p95 TTFT under 500 ms, zero hung requests, and product eval scores within noise of the API's.

**Rolling back** is a routing change at the gateway back to the hosted API, for as long as that contract is kept. If data rules mean there is no API to return to, keep the previous model version's weights on every node and roll back to that.

Left out of version one: a second model on the fleet, and batch jobs on idle night capacity.

**Expect this follow-up:** "Finance approves 300 GPUs, not 500. What do you do?" Show what 300 buys. At 4 requests a second each that is 1,200 requests a second inside the limit. Then offer the levers from step 2 in order of cost. Prefix caching and a tighter output cap are cheap. A quantized model needs an eval run. And agree which traffic gets the "busy" reply at peak. What I wouldn't do is run 300 GPUs at 6.7 and hope, because that misses the limit for everyone.

**Say this out loud:** "Measure on one node, reserve the base with finance's sign-off, shadow real traffic, then 5, 25 and 100%, holding each through a daily peak. Rolling back is one routing change."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "The same fleet must also run a nightly batch job: 40 million requests in 8 hours, with no first-token limit. How many extra GPUs?"

The twist is that the limit that sized today's fleet is gone. With nobody waiting for a first token, a GPU can run a batch of 128 at 95% load. At night 375 of the 500 GPUs are not needed for live traffic, and at 0.125 GPU-seconds per request they can do about 82 million requests in 8 hours. Check two things when you finish. Did you size the batch job with the live fleet's 4 requests a second, or work out a new figure for work with no latency target? And what happens to the batch job at 6:00 AM when the live ramp wants its GPUs back?

## GPU inference fleet sizing FAQ

### How do you calculate how many GPUs you need to serve an LLM?

Convert requests to tokens, then to GPU-seconds: prompt tokens divided by prefill speed plus output tokens divided by decode speed at your batch size. Multiply by peak requests per second, then divide by the share of each GPU you can use while still meeting your latency target.

### What is time to first token (TTFT)?

The wait from sending a request to receiving the first streamed token. It is made of network time, time in the queue, the prefill pass over the prompt and the first decode step.

### What is continuous batching?

A way of serving many requests on one GPU where the batch is rebuilt after every decode step: finished sequences leave and waiting ones join. A new request waits for the next step, not for a whole batch to finish.

### How much GPU memory does the KV cache use?

Per token it is 2 x layers x key-value width x bytes per number, held for every token of every running sequence. In this post's example that is 0.5 MB per token, so a 1,200-token sequence holds 600 MB.

### What should you autoscale LLM inference on?

Queue wait and sequences or tokens in flight per server. GPU utilisation reads near 100% under almost any load, and requests per second ignores how large each request is.

### How do you reduce LLM cold start time?

Keep weights on fast local disk, keep some nodes warm, start capacity on a schedule before the daily ramp, and restore a snapshot of an already loaded server where your stack supports it.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 13](../../3-serving-and-cost/13-llm-gateway/README.md) · [Recipe 15 →](../../3-serving-and-cost/15-voice-agent-latency/README.md)
