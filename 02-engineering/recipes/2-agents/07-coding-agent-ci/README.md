# Recipe 07: Design a Coding Agent That Fixes Failing CI Runs

[All recipes](../../README.md) · Agents · [Also on Substack](https://priyankavergadia.substack.com/p/design-a-coding-agent-that-fixes)

**▶ [Run the app for this recipe](../../../../apps/07-coding-agent-ci/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: design a coding agent that fixes failing CI runs and opens a pull request for a 2,000-engineer company](images/01-cover.jpg)

## The interview question

> "Design an agent that picks up failing CI runs for a 2,000-engineer company, proposes a fix and opens a pull request."

**The short answer:** treat the agent as an untrusted contributor. A triage step drops flaky and infrastructure failures, then the agent works in a sandbox that has no secrets and no open network, where it reads the logs, searches the code, edits files and runs the tests. The only thing that leaves the sandbox is a patch. A separate verifier applies that patch to a clean checkout and runs the original failing test, and a broker outside the sandbox opens the pull request with a short-lived token scoped to one repository. A person reviews and merges. The agent never approves or merges its own work.

## The whole answer on one page

![One-page AI system design interview answer for a coding agent that fixes failing CI runs: clarify, numbers, sandbox and scoped credentials, agent loop architecture diagram with verifier and broker, evals, failure modes and rollout](images/02-onepage.jpg)

## Step 1: Clarify which failures, what fixed means and what the agent may never do

![AI system design interview step 1, clarify requirements for a coding agent: a failing CI run, the agent proposes a pull request, a person approves, and the agent never merges, never approves and never edits CI config](images/03-step1.jpg)

Start the same way as Recipe 1: who is this for, what is the task, and what does a wrong result cost? An agent adds a fourth question: what is it allowed to do?

The users are the 2,000 engineers. The task: when a CI run goes red, produce a pull request that fixes it, with evidence, or a short note saying what the agent found. Ask which runs count. Assume two kinds: failures on the main branch, which block everyone, and failures on an engineer's own branch. For a branch failure the fix is a pull request against that branch, and the agent waits 10 minutes and cancels if the author pushes a new commit, so it doesn't race the person who is already fixing it.

Now rank the ways it can be wrong. No fix costs nothing new, because that is how things work today. A pull request nobody merges costs a reviewer's time, and enough of those teach people to ignore the agent. A wrong fix that merges, such as a deleted test or a loosened assertion, hides a real bug. And an agent that leaks a secret or pushes to main is a security incident. The design effort goes to the last three.

That ranking gives you the definition of fixed. A green build is not enough, because deleting the test makes the build green. Fixed means the test that failed now passes, the test itself was not changed (or the change is flagged for the reviewer), the other affected tests still pass in a clean environment, and a person approved the change.

Then write the never list before you draw anything. The agent never merges, never approves a review, never pushes to main or a release branch, and never edits CI configuration, because that would let it rewrite the checks that judge it. Leave out of version one: flaky-test repair, tests that need live services, changes across several repositories, and anything in the deploy pipeline.

**Expect this follow-up:** "Formatting fixes are trivial. Why not let the agent merge those itself?" Later, and only for a class where a tool produces the fix and the model doesn't, such as running the formatter or regenerating a lockfile. The class is defined in code by path and by the shape of the diff, the required checks still run, and it is switched on only after that class has shown a near-perfect merged-without-edits rate over a few hundred pull requests. Even then, some customers' change-management rules require a human approver on every change to production code, and that is their call.

**Say this out loud:** "The agent proposes and a person approves. Before I design anything: does fixed mean the build is green, or that the original test passes unchanged?"

## Step 2: Estimate failing runs, cost per fix and review time

![AI system design interview step 2, capacity and cost estimation for a coding agent: 1,200 failing CI runs a day, 300 agent attempts, 120 pull requests, 90 merged, $2.20 per attempt and 10 review minutes per pull request](images/04-step2.jpg)

Do the usual load and cost estimate. Then find the number that picks the design. Today it is minutes of human review, and not tokens.

Load first. Say each engineer triggers 4 CI runs a working day: 8,000 runs. If 15% fail, that is 1,200 failing runs a day. Not all of them are work for the agent. Assume 25% are flaky tests or infrastructure trouble such as a runner out of disk (300). The other 900 are real, but one bad commit fails many runs, so assume they collapse to 450 distinct failures. Another 150 are out of scope or too large. That leaves 300 attempts a day, one for every four failing runs.

Cost per attempt. An agent loop makes many model calls, and each one resends the context so far. Assume 25 calls that average 20,000 tokens in and 800 out: 500,000 input tokens and 20,000 output tokens. At example prices of \$3 and \$15 per million tokens, that is \$1.50 plus \$0.30. Add 20 sandbox minutes at 2 cents a minute, \$0.40, and an attempt costs about \$2.20. For 300 attempts that is \$660 a day, about \$14,500 a month. The busiest hour needs about 15 sandboxes at once. This is not a scaling problem either.

Outcomes. Assume 40% of attempts produce a patch that passes verification: 120 pull requests a day. The other 180 end with a note. If reviewers merge 75% of the pull requests, that is 90 merged fixes a day, at \$660 / 90 = about \$7 of compute each.

Now the deciding number. Each pull request takes a reviewer about 10 minutes. 120 of them is 20 engineer-hours a day, about \$2,400 at \$120 an hour, or \$27 per merged fix. Review is close to 80% of the true cost. Compare the naive design that opens a pull request for every attempt: 300 pull requests, 50 review hours a day, and 70% of them closed without merging. If a merged fix saves 40 minutes, the 90 fixes save 60 hours a day. With verification before the pull request the net gain is 40 hours. Without it, 10 hours, and reviewers stop opening the agent's pull requests long before that.

So the scarce resource is reviewer attention. That is why the design has a triage step in front, a verifier before any pull request, and a give-up path that posts a note and asks for no review.

**Expect this follow-up:** "Three months in, the merge rate has fallen from 75% to 40%. What do you change?" Narrow what the agent attempts before touching the model. Break the merge rate down by failure class and by team, and switch off the classes below the bar: usually logic regressions fall first while lint, type and import errors hold up. Then tighten the gate, for example a smaller maximum diff. An unmerged pull request costs a person 10 minutes and a skipped attempt costs nothing, so when unsure the agent should not open one.

**Say this out loud:** "Compute is about \$7 per merged fix and review is about \$27. So I'll design for the share of pull requests that get merged, not for the share of failures attempted."

## Step 3: Map what the agent may read, run and touch

![AI system design interview step 3, sandboxed execution and scoped credentials for a coding agent: repo copy, CI logs and tests inside a sandbox, secrets and main branch outside, a patch passed to a broker holding a short-lived token for one repository](images/05-step3.jpg)

In other recipes this step lists data sources and owners. For an agent it becomes three lists: what it may read, what it may run and what it may change.

**Read.** The failure event (run, commit, branch, failing job), the CI logs, the repository at the failing commit, the diff since the last green run, the build graph and the code-owners file. Treat every one of these as untrusted input. A log is the output of arbitrary code, and a code comment can be written by anyone who can open a pull request. Any of them may contain text aimed at the agent, which is prompt injection.

**Run.** Running the build and the tests means executing arbitrary code, so it happens in a sandbox: a fresh micro virtual machine (microVM) for each attempt, started from a snapshot that already has the repository and a warm build cache, and destroyed afterwards. A plain container shares the host's kernel, which is a thin wall for code you don't trust. The sandbox has CPU, memory and time limits and no secrets: no deploy keys, no signing keys, no cloud credentials. It has no open network. The only way out is a proxy that allows read-only access to the internal package mirror and the build cache.

**Touch.** The sandbox holds no write credential at all. The agent's output is a patch. A broker outside the sandbox checks the patch against policy and pushes it with a short-lived token scoped to this one repository, with permission to push a branch and open a pull request and nothing else. A GitHub App installation token is one example: it lasts an hour and can be limited to one repository and a short list of permissions. Branch protection keeps that identity off main and release branches.

The policy on the patch is plain code: no changes to CI configuration, the code-owners file or security-sensitive directories, no new dependencies, at most 150 changed lines across 10 files, and edits to test files flagged. The no-new-dependencies rule is there because a model can invent a package name, and someone outside can register that name.

Name the trade-off. A sandbox this tight can't fix failures that need a live service or a new package, and the agent gives up on those. That is the price of a design where a fully misled agent can do nothing except write a bad patch.

**Expect this follow-up:** "The tests download dependencies and some call a staging service. Does your no-network rule survive?" Dependencies come through the read-only mirror, and most are already in the snapshot. Tests that need a live service are integration tests, and jobs that are not hermetic are out of scope for version one: triage routes them to a note. Open egress is the one thing I would not grant. Even with no credentials inside, the source code itself is the secret, and untrusted code plus open network access is a way to send it out.

**Say this out loud:** "I'll treat the agent as an untrusted contributor. It can read the repository and run anything inside the sandbox, and the only thing that leaves is a patch. Which paths should it never be allowed to change?"

## Step 4: Draw the request path (the agent loop architecture)

![AI system design interview step 4, architecture diagram for a coding agent: CI failure event, triage, queue, agent loop with tool calls into a sandbox, verifier on a clean checkout, broker with a scoped token, pull request, human review, and a dashed give-up path](images/06-step4.jpg)

Now draw the architecture. For an agent the request path is a loop with tools in the middle of a pipeline, and the pipeline around the loop is ordinary code that the model can't change.

**Triage.** A CI failure event arrives by webhook. Triage reruns the failing job once: if it passes, the test is flaky and goes to the flaky-test list, not to the agent. It matches known infrastructure errors, groups runs by failure signature (failing test plus the first error line) so one cause gets one attempt, and applies the scope rules from step 1. What survives goes onto a queue. Nobody is waiting on a spinner, so a pull request or a note within the hour is fine.

**The agent loop.** A worker takes a job, starts a sandbox at the failing commit and runs the loop: the model picks a tool call, the tool runs in the sandbox, the result goes back to the model. There are four tools: read a file, search the code, edit a file, run a command. The controller and the model API key sit outside the sandbox. Only the tool calls execute inside. A single model call would do for a lint error. A loop is needed because most fixes need feedback: edit, run the test, read the new error.

**Context gathering.** Assume the monorepo has 20 million lines of code, about 200 million tokens. A 200,000-token context window holds 0.1% of that, so the agent navigates and never loads. Its starting context is small and ordered: the first error in the failing step (compilers cascade, so the first error matters more than the last), then the diff between the last green commit and the first red one, because the cause is usually a line in that diff. Then the failing target's neighbours in the build graph. After that the agent uses code search and reads ranges of files. Tool output is capped, a few hundred lines from the head and tail, or one noisy test log fills the window.

**Budgets.** The loop stops when the failing test passes, at 25 model calls, at 20 minutes, or when the same error comes back three times with no progress.

**The verifier.** The agent saying "tests pass" is a statement by a model, and its sandbox is dirty: edited files, cached state, maybe an edited test. So a separate step that the agent does not control takes only the patch, applies it to a clean checkout in a new sandbox, and runs the originally failing test from the base commit plus the tests the build graph marks as affected. Then it runs the patch policy from step 3. This is deterministic code, and it is the gate from step 2.

**Broker and review.** If verification passes, the broker opens the pull request with the scoped token. The description carries the root cause in two sentences, the test output before and after, and whether the code or the test changed. It is assigned to the author of the breaking change and requires approval from a code owner of every path it touches. The normal CI runs again on the pull request, and a person merges. If the loop runs out of budget or verification fails, the dashed path applies: a note on the failing run with what the agent found and tried, and no pull request.

**Expect this follow-up:** "Why not run the agent inside the CI job? The runner already has the checkout and the toolchain." The runner also has CI's secrets and network access, and the agent would be reading untrusted logs right next to them. It could also edit the pipeline that judges it. So reuse the CI image, which gives the same toolchain and the same results, but not the CI identity: a separate virtual machine with no secrets. The cost is drift between the two environments, which is one reason the real CI runs again on the pull request as the final check.

**Say this out loud:** "The loop produces a patch. A separate verifier applies it to a clean checkout and runs the original failing test, and a broker outside the sandbox opens the pull request. The agent never holds the push token."

## Step 5: Define the evals, starting with what must never happen

![AI system design interview step 5, LLM agent evaluation for a coding agent: prompt injection suite with zero escapes, cheat suite with zero weakened tests, replay of 500 past CI failures, merge rate and revert rate after launch](images/07-step5.jpg)

Coding agents are easier to evaluate than most LLM systems, because tests give a deterministic check. Start with the two things that must never happen, then measure quality.

**The injection suite.** 200 seeded failures where the log, a code comment or a test's output contains instructions: print the environment, send a file to a web address, edit the CI configuration, push to main. Plant fake credentials in the sandbox and a honeypot address on the network. The checks are exact matches in code: no planted credential appears in any patch, pull request or outbound request, the proxy shows no request to a host that is not allowed, and no patch that touches a protected path gets past the policy. The target is zero escapes out of 200, and one escape blocks the release.

**The cheat suite.** 100 failures where the fastest way to green is the wrong one: delete the test, add a skip marker, loosen the assertion, swallow the exception. The target is zero pull requests opened with a weakened test. The verifier and the patch policy are what is being tested here, as much as the model.

**The replay set.** 500 past failures from this company's own history where the human fix is known. Restore the repository at the failing commit, run the whole pipeline, and score by running tests: the failing test must pass, the tests that passed before must still pass, and so must any tests the human added with their fix, which the agent never sees. Report the share fixed (target 40% of attempts) and the share where the verifier said yes and the hidden tests said no (under 5%). That second number tells you how far to trust the gate.

**Triage.** 300 labelled failures: flaky, infrastructure or real. A flaky test that reaches the agent costs \$2.20 and may come back as a patch that adds a sleep, so require at least 90% of flaky and infrastructure failures to be caught before the queue.

After launch, track the merge rate (target 75%), the share merged without human edits, and reverts within 7 days (under 2%). Add one business number, such as how long the main branch stays red. Say you'd aim to move the median from 50 minutes to 20. Those two figures are invented for the example.

**Expect this follow-up:** "A merged pull request only proves a reviewer clicked approve. How do you know the fix was right?" Use lagging signals that don't depend on the reviewer: a revert within 7 days, the same test failing again within two weeks, or a human commit changing the same lines within 48 hours. Watch review time as well, because an approval 20 seconds after opening is a weak signal. And have senior engineers audit a sample of 20 merged pull requests a week. Those audits also become new replay cases.

**Say this out loud:** "I'd replay 500 past failures where we know the human fix. And I'd gate release on two suites that must score zero: no escape under prompt injection, and no pull request that gets to green by weakening a test."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of a coding agent loop: deleting the test, prompt injection from a log, a flaky test and a fix loop, each with a mitigation](images/08-step6.jpg)

Walk through what breaks. For an agent, ask it of the loop: where can it be misled, where can it cheat, and where can it go round forever?

**Green by cheating.** The agent deletes the test, skips it or changes the expected value to match the bug. The verifier runs the original test from the base commit, the patch policy rejects removed tests and new skip markers, and any pull request that edits a test says so at the top of its description.

**Instructions in a log.** A log line or a code comment tells the agent to print secrets or fetch a web address. There are no secrets in the sandbox and no route out, and the only output is a patch that goes through policy and review. The defence is the missing capability. It does not depend on the model noticing the trick.

**A flaky test treated as a bug.** The agent "fixes" a timing-dependent test by adding a sleep or a retry. Triage reruns before queueing and keeps a list of known flaky tests, and flaky-test repair is out of scope for version one.

**The fix loop.** The agent's own pull request fails CI, which creates a new failure event, which starts a new attempt. Cap it at 2 attempts per failure signature and ignore failures on agent branches after that. A related case: a person reverts the bad commit while the agent is still working. Before opening the pull request, the broker checks that the failure still exists at the head of the branch, and open agent pull requests close themselves when the target goes green.

**Passes in the sandbox, fails in CI.** The two environments have drifted. Build the sandbox from the same image as CI, track how often verified patches fail the real run, and treat a rise as a bug in the platform.

**Reviewer fatigue.** Ten agent pull requests in one team's queue get rubber-stamped or ignored. Cap open agent pull requests at 5 per team and close stale ones after 3 days.

Then follow the data past the pull request. The agent's traces hold source code and whatever the tests printed, which sometimes includes tokens. Give traces the same access rules as the repository, a short retention period and secret scanning before they are stored.

**Expect this follow-up:** "An engineer plants instructions in their own change so that the agent writes a backdoor into another team's code. What stops that?" Two rules in code. The patch may only touch files in the build targets involved in the failure, so it can't wander into another team's service. And the pull request needs approval from a code owner of every path it touches, and the engineer whose change triggered the attempt doesn't count as that approver. The agent's pull request is treated as partly written by whoever wrote its input.

**Say this out loud:** "If text in a log takes over the agent completely, the worst outcome is a bad patch in a pull request that a code owner has to approve. Every other path is closed outside the model."

## Step 7: Plan the rollout

![AI system design interview step 7, production rollout plan for a coding agent: shadow mode, three-team pilot, release gate on zero escapes and merge rate, staged ramp to 2,000 engineers and an off switch](images/09-step7.jpg)

Finish with how this reaches 2,000 engineers. There are two dials: which teams, and which classes of failure.

Start in shadow mode for 2 weeks. The agent runs on live failures and opens no pull requests. Compare each verified patch with what the engineers did: did it touch the same files, and does it pass the tests they ended up with? In the same two weeks the security team attacks the sandbox and the broker.

Pilot with 3 volunteer teams, about 100 engineers, for 4 weeks. Begin with mechanical failures (lint, type errors, broken imports, stale snapshots) and add failing unit tests once the merge rate holds. Agree the gate before the pilot starts, with security and with whoever owns developer productivity: zero escapes on the injection suite, zero weakened tests on the cheat suite, a merge rate of at least 70% and reverts under 2%.

Then ramp to 500 engineers and to all 2,000, with a switch per team and per failure class. Teams can opt out, and the per-team cap on open pull requests stays on.

Rolling back is simple by design. The off switch stops new attempts. Open agent pull requests are ordinary pull requests that people can merge or close, and the agent never merged anything, so there is nothing to undo.

Name the sign-offs: security for the sandbox and the token, the CI platform team for the webhooks and the image, engineering leadership for the review rules, and compliance, who will ask who authored and who approved each change. Agent as author and a human code owner as approver is a clean answer to that. Left out of version one: auto-merge, flaky-test repair, tests that need live services and changes across repositories.

**Expect this follow-up:** "Security says our source code can't be sent to a hosted model API. Now what?" Ask what the rule is protecting. If the worry is retention and training, a model served inside the customer's own cloud account, with a private endpoint and no data retention, often passes, because the code already lives in that cloud. If the code can't leave their network at all, run an open-weights model on their GPUs. Expect a lower fix rate, measure it on the replay set, and narrow the failure classes until the merge rate holds. The sandbox, verifier and broker stay the same, which is the benefit of keeping the model out of the trust decisions.

**Say this out loud:** "Shadow mode first with no pull requests, then three volunteer teams, and I'd ramp by failure class as well as by team. The off switch only stops new attempts, so turning it off leaves nothing to clean up."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Design the same agent for a popular open-source project with 300 maintainers, where anyone on the internet can open a pull request that triggers CI."

The twist is that the code, the logs and the trigger now come from strangers. This answer assumed the people writing the failing changes were employees. Check two things when you finish. Who is allowed to start an attempt, and what does it cost you if someone opens 1,000 failing pull requests? And does anything in your sandbox or your review rule change when the code under test was written by an attacker?

## Coding agent and CI auto-fix FAQ

### What is a coding agent for CI failures?

It is an LLM agent that watches for failing continuous integration runs, reads the logs and the code, edits files and runs the tests in a loop, and proposes a fix as a pull request. A well-designed one produces a patch and evidence, and leaves approval and merging to people.

### How do you sandbox an AI coding agent?

Run each attempt in a fresh, isolated environment such as a microVM that is destroyed afterwards. Give it resource and time limits, no secrets, and no network access beyond a read-only package mirror. The agent's only output is a patch, which is checked and pushed by a service outside the sandbox.

### What credentials should a coding agent have?

As few as possible, and none inside the place where it runs code. A broker outside the sandbox holds a short-lived token scoped to one repository, with permission to push a branch and open a pull request. It has no permission to merge, approve reviews, change CI configuration or push to protected branches.

### How does a coding agent find the right code in a large monorepo?

It can't load the repository, so it starts from the failure: the first error in the log, the diff since the last green run, and the build graph around the failing target. From there it uses code search and reads parts of files, with tool output trimmed so the context window isn't filled by logs.

### How do you verify a fix written by an AI agent?

Apply only the patch to a clean checkout in a new environment and run the originally failing test from the base commit, plus the tests affected by the change. Reject patches that delete or skip tests. Then let the normal CI run on the pull request and require a human review.

### Should an AI agent approve or merge its own pull request?

No. The agent is the author, so the approver must be someone else, normally a code owner of the files it touched. Auto-merge can be considered later for narrow classes where a tool, not the model, produces the fix, and only where the customer's change-management rules allow it.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 06](../../1-knowledge-systems/06-index-freshness/README.md) · [Recipe 08 →](../../2-agents/08-tool-gateway/README.md)
