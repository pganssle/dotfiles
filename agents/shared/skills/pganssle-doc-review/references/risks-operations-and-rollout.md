# Reference: Risks, Failure Modes, Security, Operations, Migration & Rollout

Pattern catalog for Pass 3 ([`pganssle-risks-and-rollout`](../pganssle-risks-and-rollout/SKILL.md)).

## A. Feedback Loops & Validation
- **Cost of a bad input**: estimate how long a mistake takes to fix once it ships (a re-release, a slow rollout, a cache that must expire), then demand validation proportional to it — before the irreversible step, not after.
- **Concrete validation ideas** (not "add validation"): parse/validate the artifact locally in the same way the consumer will; make a throwaway call that proves it works end-to-end; print an identifier (hash, fingerprint) in the same format the downstream system displays so humans can compare.
- **Detect at the right stage**: a check that only fires when two build environments differ is "*way* too late… end users (who can't do anything about it) will start having `pip install` fail on them, because the people who can make the change don't build an sdist then test building wheels from it on every platform."

## B. Rollback & Change Safety
- Check rollback windows against destructive steps: if a config can revert for N days, don't delete what the old config needs before then.
- Prefer keeping one prior version around and merging manual touches into one recurring step (add new, delete n-2).
- Fewer manual touches per operation = fewer chances to get it wrong.

## C. Alerting & Observability Realism
- Is the metric even emitted today?
- Will normal behavior trigger it (routine expirations, retries)? Alert on the specific failing path.
- Does the code path surface the signal, or does an error get swallowed and turn into a different exception?
- Does this push the estimate? Say so.

## D. Security & Trust
- **Code execution on install**: names and formats that hide "this is a source distribution" mean "people won't realize that installing it executes arbitrary code (`setup.py`)."
- **Supply chain / dependency confusion**: "If you have a misconfigured installer, the download for `mycompany::glorb` would simply fail" instead of pulling a malicious public package of the same name.
- **Name squatting**: "Standard library module names are reserved to prevent squatting" — a plan that relies on anyone uploading a package with that name is wrong.
- **Secret handling**: every download/export of a credential is a leak opportunity; weigh rotation frequency against handling risk; ask how incident response is practiced.
- **Untrusted contributions in trusted environments**: running reviewed outside code may be fine, but don't promise logs or other exfiltration channels.
- **Publishing**: prefer automated trusted-publishing flows over humans running upload tools by hand.
- **Trust in metadata**: if a value can't be trusted from the artifact, say how a consumer knows; "I think this is exactly what specs are for — aligning tools so PyPI doesn't accept something an installer rejects."

## E. Reliability, Capacity & Data Integrity
- "Is there danger of data loss in any of the processes?"
- Failover asymmetry: what happens when each component dies, and what's the bottom line?
- Scaling lever: state clearly what you can actually scale.
- Queueing near capacity: what happens when execution time exceeds the interval? Back the answer with a quick model or simulation, not intuition.

## F. Migration & Deprecation
- Every deprecation needs: migration targets for each removed piece (not just the headline use case), a full rollout plan, and how to declare a dependency on the transitional package.
- "Zero-cost to leave it in" is false: you'd have to disable tests, stop triage, and refuse PRs — then it bitrots and breaks at a random, unpredictable time. A deprecation timeline is better than random breakage.
- Avoid making a heavyweight build tool a runtime dependency to get a few utilities; aggressively deprecate shims there *before* the upstream removal ("we want *fewer* people running around with `setuptools` installed, not more").
- Roll out without breaking day one: allow "dynamic" broadly, start with what's known-static, improve heuristics silently, fall back to "warn and mark dynamic" when unsure ("we're basically no *worse off* — that's the status quo").
- Breaking changes in implementations: call them out with expected blast radius ("a breaking change, but a pretty obscure breakage not likely to affect many packages directly").
- Version skew across tool invocations (the downloader and installer may be different versions).
- Progressive enhancement: legacy-compatible default plus a marker that new tools can detect; "transparent to everything not looking for it."
- Coordination reality: name which parties must change (backends, frontends, index, mirrors) and note that mirrors often lag years behind.
- Funding/staffing reality: "Everything above is *a huge amount of work* and much more likely to go smoothly with funding for someone to do it."

## G. Release & Launch Plans
- Buffers: artifacts ready well before the deadline; qualification takes longer than expected.
- Timeline: a code freeze with hard and soft deadlines, anchored at the task list.
- Define "test": exhaustive tests on staged artifacts; publish those exact (or reproducible) artifacts; download and verify the hash is identical; a fresh-install smoke test alone has little value by comparison.
- What can be tested ahead of time — say so in prose.
- Ownership: who owns this for the first release, who owns it long term? (anchor at Goals)
- Data-flow clarity: where does the artifact go after build, who pulls it, which steps are manual?

## H. Opportunity Cost & Sequencing Risk
- If a migration consumes a large fraction of the remaining runway, compare it against work that won't need redoing afterwards.
- Separate sunk cost from real cost ("'the work we just did is useless' isn't a reason by itself").
- "In any case, I think it's more important to get the hook *right* than it is to get it *right now*" — when urgency is not real, say so.

## I. Runbook Correctness
- Bypass procedures (force-pushing around broken history, manual uploads) are usually wrong; describe the correct procedure and link the canonical write-up.
- Runbooks should trigger the real build/release systems, not ad-hoc local reproductions.

## J. Spec Edge Cases (with Pass 2)
- Ambiguous call semantics: "In `def f(x=None, /, y)`, would `f(1)` mean `f(None, 1)` or be invalid?"
- Formats the data model can't represent (`--MM-DD` with no year): enumerate options (don't support / fill current year / user-specified default).
- Adjacent standards that don't match (an RFC requiring an offset vs. naive datetimes; comma decimal separators used by the `logging` module's default format).

## v3 Owner-Pass Patterns (mirrors the sub-skill)

### A. Migration Hazards for Incumbent Forms (Per Field)
- **Trigger**: a field's allowed format is narrower than what incumbent tools accept today.
- **Action**: list the forms the doc's ecosystem uses today. Flag each one that can't be expressed as a **migration hazard**, since those users get pushed into the escape hatch. For *that field*, propose a backwards-compatible future extension, even if nobody has asked for one.

### B. Time-Boxed Provisional Acceptance
- **Trigger**: a `review`-stage proposal where an implementation exists or is imminent.
- **Action**: recommend provisional acceptance with a short window, to surface friction in the hardest incumbent implementation, and ask whoever has implemented it for feedback. Save "proof of concept before acceptance" for early drafts.

### C. Approval-System Invariants
- **Trigger**: a doc adds or changes an approval or re-approval step.
- **Action**: list the approval system's invariants: how many distinct approvers, whether approvals carry over across revisions or systems, and any author-vs-approver restrictions. Check that the documented path satisfies all of them for each author type (internal and external). If it doesn't, say the change gets stuck. Then suggest the configuration-level fix that removes the manual step, not just the workaround.

### D. Governance & Process Mechanics, Concretely
- **Trigger**: a doc defines votes, thresholds, quorums, or other decision rules.
- **Action**: replace "clarify the mechanics" with the failure you'd expect under the stated rules (e.g. a threshold that becomes unreachable as membership drifts, or a tally that's noisy or manual) and a concrete mechanism that avoids it.

### E. Audience Reachability
- **Trigger**: links, steps, or channels that external readers will use.
- **Action**: check whether someone without internal access, or without a particular vendor account, can actually use them. If not, say so explicitly in the doc and/or suggest a platform-native alternative that needs no extra account or access.

### F. Postmortems: Lessons → Actions, at the Passage
1. Every "lesson learned" must imply an action. If it's only a caution, comment *at that lesson* and ask what the action is.
2. If a mitigation was filed close to a deadline that was known well in advance, ask what caused the delay and suggest a process buffer. Don't stop at blaming the external system.
3. Automation that acts at a deadline should check live state at that point, not cached state. Say so at the trigger passage.

