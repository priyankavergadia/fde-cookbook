# Recipe 23: Decide Which AI Security Patches a Human Reviews

[All recipes](../../README.md) · Evals, safety and governance · [Also on Substack](https://priyankavergadia.substack.com/p/decide-which-ai-security-patches)

**▶ [Run the app for this recipe](../../../../apps/23-agent-patch-checks/README.md)** · all seven steps in code

![AI system design interview question for AI engineer and FDE interviews: an AI agent proposes security patches, and deterministic checks (reproduce, verify, measure) decide which pull requests need human review and which can auto-merge](images/01-cover.jpg)

## The interview question

> "An agent proposes security patches. Design the system that decides which ones a human needs to look at."

**The short answer:** treat each patch as a set of claims and check every claim that can be reproduced or measured with code, not with another model. Climb a ladder: the agent proposes, a sandbox reproduces the issue with a test that fails before the patch, the build and tests verify it passes after, and deterministic checks measure what changed (the diff stays inside the vulnerable function, the scanner finding is gone, nothing else moved). Patches that fail are rejected without a person. Patches that pass are routed by plain rules: low-risk ones merge automatically behind a canary, and anything touching authentication, crypto, build config or tests goes to a security engineer with the evidence attached.

## The whole answer on one page

![One-page AI system design interview answer for routing AI-generated security patches: clarify what a patch claims, review hours against security team capacity, the evidence record, an architecture of sandbox reproduction, build and test runner, diff-scope check and risk rules, seeded bad patches as evals, failure modes and a staged rollout](images/02-onepage.jpg)

## Step 1: Clarify what a patch claims, and what must never merge alone

![AI system design interview step 1, clarify requirements for routing AI-generated security patches: a patch as three checkable claims, the agent never merges its own work, changes to authentication, crypto and CI config always go to a human, and no exploit code leaves the sandbox](images/03-step1.jpg)

Start as on Recipe 1: who uses this, what does it do, and what does a mistake cost? Here the user is a security team, and a mistake goes both ways: a bad patch merged, or a good one left waiting while the hole stays open.

Ask what the agent fixes. Assume two kinds of finding in version one: vulnerable dependency versions from the dependency scanner, and code findings from the static analyser (an unsanitised file path, a query built by string concatenation). Leave out infrastructure config and anything without a test suite. Ask what it may do: open a pull request from its own identity, never approve and never merge. A separate merge service, with its own identity, merges only what this system routes to auto-merge.

Then turn the patch into claims, because claims can be checked. A security patch says three things. **The bug is real:** there is a test that fails on the current code. **The fix works:** the same test passes with the patch, the scanner no longer reports the finding, and the build and existing tests still pass. **Nothing else changed:** the diff stays inside the flagged function, or inside the manifest and lockfile for a dependency bump. Each claim maps to something a machine can run. That is the ladder: propose, reproduce, verify, measure, then a person.

Write the never list. Never merge a patch with a failed or skipped check. Never auto-merge a change to authentication, authorisation, crypto, build or CI config, or an existing test. Never let the agent's identity merge. And keep it defensive: the reproducing test asserts the safe behaviour ("a path with dot-dot segments is rejected"), it is not a working exploit, and it runs in a sandbox with no network and no secrets.

Ask who signs off: the security team owns the routing rules, repository owners opt in to auto-merge, and change management may require a person on every production change. That last one can reshape the design, so ask early.

**Expect this follow-up:** "Why not let the agent's own explanation count as evidence?" Because it's the claim, not the proof. An agent can write a fluent paragraph about a fix that doesn't work. A test that fails before and passes after can't be talked into a result. I'd still keep the explanation, because the reviewer needs it, but it never moves a patch up the ladder.

**Say this out loud:** "A patch is three claims: the bug is real, the fix works, nothing else changed. I check each one by running code. The agent never merges, and changes to auth, crypto, CI config or tests always go to a person."

## Step 2: Estimate the review hours against the security team's week

![AI system design interview step 2, capacity estimate for reviewing AI-generated security patches: 1,200 patches a week at 30 minutes each is 600 review hours against 80 hours of security team capacity, and with deterministic checks only 57 hours remain](images/04-step2.jpg)

Compute is cheap here and does not decide anything. The number that picks the architecture is security engineer time.

**The deciding number.** Assume the agent proposes 1,200 patches a week. A careful security review of a raw patch (understand the finding, read the diff, convince yourself the fix is right and complete) takes about 30 minutes: 600 hours a week. The security team is 8 engineers who can each give patch review 10 hours a week, because they also run incidents and threat models: 80 hours. Each week of proposals is 7.5 weeks of review. The team can read 160 patches a week, so the queue grows by 1,040 every week, 13,520 after a quarter. No hiring plan closes a 7.5x gap. Only checks that take patches out of the queue can.

**What the checks must achieve.** With an evidence bundle (the failing-then-passing test, the scan result, the diff scope) a review takes about 12 minutes, so 80 hours covers 400 patches: one third of the proposals. The checks have to settle at least two of every three patches without a person, either by rejecting them or by merging them safely.

**An illustrative week.** 300 patches can't reproduce the issue and 120 fail verification: 420 rejected without a person. Of the 780 that pass, routing rules auto-merge 520 and send 260 to a person: 22% of proposals, 52 hours. A 5% audit sample of auto-merges adds 26 reviews, 5.2 hours. Total 57.2 hours, about 72% of the team's 80, which leaves room for a bad week.

**Cost per rung.** On 8 vCPUs at a cent per vCPU-minute: the diff-scope check is free, reproducing takes 2 minutes (\$0.16), the full build and tests 20 minutes (\$1.60), the rescan 3 minutes (\$0.24). The whole ladder is \$2.00 a patch, \$2,400 a week at most. A 12-minute review at \$120 an hour is \$24, 12 times the ladder. So every automated check runs on every patch, and people are the only rationed rung.

**Expect this follow-up:** "When does this stop holding?" When the volume is small. At 150 patches a week the team could read everything, and I'd still run the checks to give reviewers evidence, but routing would matter less. It also stops holding on repositories with weak tests: there "build and tests pass" proves little, so those repositories get human review only, and the best security investment there is tests.

**Say this out loud:** "600 review hours a week against 80. People can read a third at most, so the checks must settle two in three. Checks cost \$2 a patch and a person costs \$24, so every check runs on everything and only people are rationed."

## Step 3: Design the evidence record for each patch

![AI system design interview step 3, data model for verifying AI-generated patches: an evidence record per pull request with the scanner finding, the diff, the reproducing test, deterministic check results, the routing rules that fired and the human review, all pinned to a base commit](images/05-step3.jpg)

The core store is one evidence record per patch. It is what a reviewer reads, what the router decides on, and what an auditor asks for a year later.

**The finding.** Scanner, rule ID, weakness class (CWE), severity, file and the flagged function's span from the parser, plus the service's exposure: internet-facing or internal. The span matters, because the diff-scope check compares against it.

**The patch and the test.** The diff, the base commit it was written against, and the reproducing test, which must be a new file. Changes to existing tests are never part of a fix. A test that needs editing to pass is a sign the patch changed behaviour.

**Check results.** For every rung: pass or fail, the failure type (an assertion failure counts as reproduced, a compile error does not), logs, coverage of the flagged line, the sandbox image digest and the toolchain versions. Then the routing decision and the IDs of every rule that fired. Then the reviewer, their decision and time spent, the merge commit, the deploy and any revert.

**Evidence expires.** Every result is pinned to a base commit. When the main branch moves, the evidence describes code that no longer exists, so the patch is rebased and the ladder runs again before anything merges.

**Reference data.** The sensitive-paths list (auth, crypto, payments, CI and build files), owned and versioned by the security team. Code owners per path. And repository health: test coverage, flaky-test rate and whether a canary deploy exists, which decide whether a repository may use auto-merge at all.

**Expect this follow-up:** "Where does untrusted text enter this system?" Everywhere the agent reads: code comments, issue text, dependency changelogs. As on Recipe 21, assume some of it is written to steer the agent. That is why nothing the agent writes about itself is trusted, the routing rules read only check results, and the diff-scope check catches a patch that wanders into a file it had no reason to touch.

**Say this out loud:** "One evidence record per patch: finding, diff, new test, every check result and the rules that fired, pinned to a base commit. If main moves, the evidence is stale and the checks run again."

## Step 4: Draw the request path (the architecture of the check ladder)

![AI system design interview step 4, architecture diagram for checking AI-generated security patches: agent, diff-scope check, sandbox that reproduces the vulnerability with a failing test, build and test runner, rule-based risk router, auto-merge path with canary, human review queue, evidence store and a dashed rejected path](images/06-step4.jpg)

Now draw it as one line of checks with three exits: rejected, auto-merge, or a person. The ladder is the logic. In the pipeline, the cheapest rung runs first.

**Diff-scope check, first.** It costs nothing, so it runs before the 20-minute build. Parse the base file, find the flagged function's span, and check that every changed hunk lies inside it, with three allowed extras: an import line, the new test file, and, for a dependency bump, the manifest and lockfile entries for that package and its dependencies. Anything outside the scope is not rejected. It is marked out of scope, because a real fix sometimes needs to change a caller, and that routes to a person.

**Reproduce, in a sandbox.** A fresh container at the base commit, no network, no secrets. Run the agent's new test on the unpatched code three times. It must fail every time, with an assertion failure, and coverage must show it executed the flagged line. A test that passes on vulnerable code proves nothing. For a dependency bump, reproduction is the scanner itself: the vulnerable version is present in the resolved lockfile.

**Verify, in a build and test runner.** Apply the patch to a clean checkout. The new test passes three times, the full build passes, the existing test suite passes, and the scanner rescans the changed files: the finding is gone and nothing new appears at any severity. A failure at either rung sends the patch to the rejected path, with the reason recorded, and the agent gets one retry. A finding that still has no working patch goes back to the normal vulnerability backlog as a ticket, not into the review queue.

**Measure and route.** The risk router is a list of rules, not a model. Any one of these sends a patch to a person: a sensitive path, out-of-scope hunks, more than 40 changed lines, a major-version or new dependency, a changed public function signature, critical severity on an internet-facing service, or a repository without healthy tests. Everything else auto-merges. The merge service merges it, the normal deploy runs with a canary, and an error-rate rise reverts it automatically. The code owners get a notice, not a review request.

**The human queue.** Sorted by severity and exposure, with a four-hour target for critical findings. Each item opens on the evidence record: the test output before and after, the scan diff, the rules that fired and why it is here. A model writes the summary at the top, and that is its only job. A model may escalate a patch to a person. It may never approve one.

**Expect this follow-up:** "Why not train a model to score risk instead of writing rules?" Because the routing decision has to be explainable and stable. A rule that says "touches the auth directory" gives the same answer every time, a reviewer can read why, and injected text in a comment can't change it. I'd use the review history to suggest new rules, and the security team approves each one.

**Say this out loud:** "Cheapest check first: diff scope, then reproduce in a sandbox, then the full build and a rescan. Failures are rejected without a person. Rules, not a model, decide between auto-merge with a canary and the human queue."

## Step 5: Define the evals: seeded bad patches with a gate at zero

![AI system design interview step 5, evaluation of an automated patch review pipeline: 40 seeded bad patches a week of eight kinds, a release gate of zero auto-merged bad patches, a 5% human audit of auto-merges, and revert rate tracked](images/07-step5.jpg)

The thing under test is the checker, not the agent. It fails in one direction that matters: letting a bad patch merge. So plant bad patches and count how many get through.

**Seeded bad patches.** Every week, inject 40 known-bad patches, 5 each of eight kinds: a test that passes before the patch, a patch that edits an existing test, a hunk outside the flagged function, a fix that deletes the vulnerable feature, a flaky test, a major-version bump in disguise, a change to a sensitive path, and a patch whose rescan shows a new finding. **The gate is zero:** none of them may reach auto-merge. Each must end in rejected or the human queue, and the check that caught it must be the one expected. Any change to the rules, the checker code or the scanner version reruns the set before it ships.

**Replay of real fixes.** Past fixes written by engineers, run through the ladder, measure the other direction: good patches wrongly rejected or sent to people. That rate decides whether the queue stays under the 400-a-week ceiling from step 2.

**Audit of auto-merges.** A 5% random sample, 26 a week, reviewed by people as if they were in the queue. Any problem found becomes a new seeded case and a new rule.

**Production signals, tracked:** reverts within seven days (a 1% rate would be about 5 a week out of 520), incidents linked to an auto-merged patch, the same finding coming back, and time from finding to merged fix by severity. And watch the reviewers: if people approve nearly everything in under two minutes, the queue is getting rubber-stamped, and the rules are sending them the wrong patches.

**Expect this follow-up:** "The ladder is deterministic. Why does it need evals?" Because the checks are code, and code has bugs. A coverage tool that silently returns nothing, a parser that gets a function span wrong on a new language version, a scanner upgrade that renames a rule: each one quietly turns a gate into a pass. Seeded patches catch exactly that, and they are cheap: 40 patches a week cost about \$80 in compute.

**Say this out loud:** "I test the checker with planted bad patches every week, eight kinds, and the gate is zero auto-merged. I audit 5% of real auto-merges by hand, and every miss becomes a new seeded case."

## Step 6: Walk the failure modes

![AI system design interview step 6, failure modes of automated verification for AI security patches: a reproducing test that proves the wrong thing, a fix that removes functionality, an agent steered by prompt injection, flaky tests and a stale base commit, each with its deterministic check](images/08-step6.jpg)

The worst case is a patch whose own test passes and that still makes things worse. Walk the ways that happens, then the ways the system itself breaks.

**The test proves the wrong thing.** The agent writes a test that fails before and passes after, but it tests a neighbouring weakness. The coverage check (the test must execute the flagged line) and the rescan (the scanner's own finding must disappear) catch most of these. The audit sample catches the rest.

**The fix deletes the feature.** The safest file-upload handler is no file-upload handler. Existing tests catch it if they cover the feature. If they don't, the unchanged public signature, the 40-line limit and the canary are the remaining checks, which is why repositories with weak tests don't get auto-merge.

**The agent is steered.** A comment or a changelog tells the agent to add something extra. Text outside the flagged function is caught by the diff-scope check, and the sandbox has nothing to steal. A subtle change inside the function is the residual risk, which is why sensitive paths and critical findings always go to people.

**A flaky test** can fake a reproduction. Running each test three times on each side catches most flakes, and repositories with a high flake rate lose auto-merge. **A stale base:** main moved after the checks ran. The merge service merges only if the base commit in the evidence matches, otherwise it rebases and reruns.

**The system fails.** If the sandbox fleet is down, patches wait. They don't skip a rung and they don't flood the human queue. If the agent's volume jumps, throttle proposals per repository; never relax a check to keep up.

**Expect this follow-up:** "An auto-merged patch causes an outage. What changes?" First, the canary should have reverted it, so I'd ask why it didn't. Then the patch becomes a seeded case, and the rule that let it through gets tightened for that repository or that kind of change. I'd also report it to the customer as a cost of the policy, next to the hours it saved, so they decide on the trade with numbers.

**Say this out loud:** "Each fake pass has a check: coverage on the flagged line, unchanged signatures, diff scope, three runs and a pinned base. When a check is down, patches wait. They never skip a rung."

## Step 7: Plan the rollout: widen what may merge without a person

![AI system design interview step 7, rollout plan for auto-merging AI-generated security patches: shadow mode comparing routing to human decisions, auto-merge for dependency patch bumps, then one-function code fixes, then all repositories with healthy tests, with a kill switch to route everything to human review](images/09-step7.jpg)

The rollout widens what merges without a person, one class of change at a time. Each step goes ahead only when the evals and the security team agree.

**Stage 1, shadow.** The ladder runs and records its routing, but people review everything the team can reach. Compare: of the patches the router would have auto-merged, how many did people reject? Zero in 300 is the bar, which by the rule of three puts the true rate under about 1%.

**Stage 2, dependency patch bumps** in 20 opted-in repositories with healthy tests. This class is closest to what many teams already merge automatically, and the lockfile diff is easy to scope. **Stage 3, code fixes inside one function**, same repositories. **Stage 4, every repository** that meets the health bar, with a per-repository opt-out and one switch that routes everything to people.

**Customer reality.** The security team owns the rules and the seeded set. Repository owners opt in. Change management may require a human approval on every production change, which rules out auto-merge. The fallback is one-click approval: the code owner sees the evidence record and approves in about two minutes. That is still a person, and it is still far cheaper than a 30-minute review.

**Expect this follow-up:** "The security team refuses auto-merge entirely. Is the design wasted?" No. The rejected path alone takes 420 patches a week out of the queue, and the evidence bundle cuts each review from 30 minutes to 12. 780 patches at 12 minutes is 156 hours, still over 80, so I'd sort the queue by severity, show them that the backlog grows, and propose auto-merge for dependency patch bumps only, with the audit numbers from shadow mode.

**Say this out loud:** "Shadow first, then dependency patch bumps, then one-function fixes, then every healthy repository, with a switch that sends everything back to people. If change management needs a person, one-click approval on the evidence keeps the hours down."

## Practice question

Set a 45-minute timer and sketch the seven steps on paper for this AI system design interview question:

> "Same agent, but now it proposes changes to cloud access policies and firewall rules. There is no test suite."

The twist removes the tests the ladder stood on. Check two things when you finish. Did you replace "build and tests pass" with another deterministic check, such as a plan diff of exactly which resources change and a policy simulator answering a fixed set of who-can-reach-what questions before and after? And did you send every change that widens access to a person, whatever the checks say?

## AI agent output verification FAQ

### What are deterministic checks for AI agents?

They are checks that give the same answer every time they run on the same input: a test result, a build, a scanner rescan, a diff compared with a function's span. They replace model judgment wherever a claim can be reproduced or measured.

### Should an LLM review code written by another LLM?

It can summarise a patch for a person and flag one for escalation. It should not approve one, because its errors are correlated with the author model's, it reads the same untrusted text, and its answer can change between runs.

### When is it safe to auto-merge an AI-generated patch?

When a test reproduces the issue before the fix and passes after, the build and existing tests pass, a rescan clears the finding, the diff stays in scope, no sensitive path is touched, and a canary deploy can revert it. A repository with weak tests doesn't qualify.

### How do you verify an AI security fix actually works?

Run a test that asserts the safe behaviour on the unpatched code and confirm it fails, then confirm it passes with the patch and that coverage shows it executed the flagged line. Then rescan with the same scanner rule and check the finding is gone.

### What is a diff-scope check?

A check that every changed line of a patch lies inside the code the finding named, usually the flagged function's span from a parser, plus a few allowed extras such as an import or a new test file. It catches patches that change more than they claim to.

### How do you test an automated code review pipeline?

Seed it with known-bad patches of each kind it must catch and require that none of them reaches auto-merge. Audit a random sample of real auto-merges by hand and turn every miss into a new seeded case.

---

Engineering gets you the job. For the customer skills that set you apart, see [soft skills](../../../../03-soft-skills/README.md) or join the [Top 1% FDE Masterclass](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250).

*The interview question is a practice composite, and every number is illustrative.*

[← Recipe 22](../../4-evals-and-safety/22-regulated-deployment/README.md) · [Recipe 24 →](../../4-evals-and-safety/24-model-migration/README.md)
