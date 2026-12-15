# Voice & Examples — Risks, Operations & Rollout

Paraphrased from real, public `pganssle` reviews (packaging PEPs, deprecation proposals, pre-PEP threads). Entries marked *(synthetic)* are generic shapes for situations the public corpus doesn't cover. Reuse the reasoning pattern; never transplant project names into unrelated docs.

## Who Sees the Failure

**Detected too late**
> I don't really make a distinction between the two tools, but either way what you are describing is worse than the alternatives, because it will only detect an issue if the sdist build environment doesn't match the wheel build environment. That's *way* too late in the process. It means *end users* (who can't do anything about it) will start having `pip install <x>` fail on them, because the people who can make the change before a release don't build an sdist and then test building wheels from it on every other platform.

**Enumerating the only options**
> The only things we can do are:
> 1. Have the wheel build pull anything static from the sdist metadata first, ignoring conflicting generated values.
> 2. Detect at sdist build time whether a value is static and raise an exception — which, without parsing the AST, means assuming anything passed in code is dynamic and will likely break *a lot* of builds.
>
> Neither is especially desirable from a user experience or adoption point of view.

## Feedback Loops & Validation *(synthetic)*

> If a bad upload takes several days to roll out a fix, we probably want a much faster feedback loop before it ships. Some ideas:
> - Validate the artifact locally the same way the consumer will.
> - Make a throwaway end-to-end call to confirm it actually works for the expected identity.
> - Print the fingerprint in the same format the downstream UI shows, so we can compare directly.

## Rollback Safety *(synthetic)*

> If the config can revert for longer than the 24h window, deleting the old key at 24h breaks things on revert. Keeping one old version around and merging the two manual steps (add N, delete N-2) is simpler and safer.

## Security & Trust

**Code execution hidden by a name**
> A few potential consequences of people not understanding that the new name means "source distribution":
> 1. People won't realize that installing it executes arbitrary code (`setup.py`).
> 2. People who "always build from source" may increasingly build from the repo instead.
> 3. People will think the new thing replaces the other format and may not even distribute wheels.

**Fail closed on dependency confusion**
> The benefit of this is that you don't have to register anything with the public index *and* you're not subject to an attack where someone uploads malicious code under the same name and a misconfigured installer pulls it in — if you have a misconfigured installer, the download for `mycompany::glorb` would simply fail.

**Squatting**
> And no, random people can't add a package with that name to the index because it's "open source" — or at least they *shouldn't be able to*, since standard library module names are reserved to prevent squatting.

**Untrusted code and exfiltration** *(synthetic)*
> Running reviewed outside code in a trusted environment may be fine, but I don't think we can also provide an exfiltration channel like logs, so promising them seems inaccurate.

## Unmentioned Costs

> However, one cost I think has not been mentioned here is the effect this could have on build times. In my experience, compile times for the new language are *much* slower than for C. On my 2019 laptop, from a fresh clone, I can build the whole thing in 2m50s (with `make -j`)… If build times were 2x slower that would be acceptable for a significant reduction in security-critical bugs, but I wouldn't love it if it were much slower than that.

## Migration & Deprecation

> If you want to say that the only cost to leaving it in the standard library is disk space, you need to disable its tests so it can't break the build, stop people filing issues (triage takes time!), and stop PRs modifying it. In that scenario, different parts will break randomly at different times as bitrot sets in. A deprecation has a clear timeline for when it breaks; bitrot happens at a random, unpredictable time.

> I *do not* think it would be good if, going forward, everyone started adding the build tool as a dependency for runtime helpers. We want *fewer* people running around with it installed, not more.

> On the other hand, if we allow basically all fields to be dynamic, we can roll out *today*, and everyone with declarative config opts in immediately. We can gradually add heuristics without worrying about being perfect, because the metadata upgrades happen silently as the heuristics improve — and fall back on "warn and emit dynamic fields" when we don't understand something.

> That would be a breaking change in the build tool, but a pretty obscure breakage not likely to affect many packages directly.

> We're in for some breakage if new versions of the download command pull the new format by default, since the tool you use for downloading and the one you use for installing may be different versions — but maybe this is acceptable?

> I suspect many mirrors would not immediately update to expose this information (many only added `Requires-Python` support years later, if at all), but "this breaks on an out-of-date index" is no worse than the status quo.

> Note: everything I said above is *a huge amount of work*, and is much more likely to go smoothly if we can get funding for someone to do it.

## Release & Launch *(synthetic)*

> This is cutting it *extremely* close. Artifacts should be ready at least a day in advance; qualification usually takes longer than expected.

> What does it mean to "test" here? I'd fully verify the staged artifacts with the real test suites, publish those exact files, then download a copy and verify the hash is identical.

> Who owns this for the first release, and who owns it long term? (anchored at Goals)

## Urgency

> In any case, I think in this situation it's more important to get the hook *right* than it is to get it *right now*.

## Anti-Examples
- ❌ "Consider adding monitoring." → ✅ name the metric, what normal behavior would trip it, and whether it's emitted.
- ❌ "What is the rollback plan?" as a bare question at the end → ✅ anchor at the destructive step with the specific window that makes it unsafe.
- ❌ "Backwards compatibility may be affected." → ✅ "The downloader and installer may be different versions, so…"

## Owner-Move Shapes (synthetic, domain-neutral)

**Per-field extension**
> A lot of projects compute this value at build time, and that can't be written as a literal here, so they'll all need the escape hatch. Could we reserve a structured form for this field so a later revision can support that without breaking anyone?

**Provisional acceptance**
> One tool already implements this, so I'd provisionally accept with a short window and see what breaks in the hardest existing implementation. It would be good to hear from whoever built it.

**Approval invariants**
> IIUC the merge gate needs two distinct approvers and drops approvals on new commits. If an external contributor pushes a fix after review, this path leaves the change stuck. Could the gate keep approvals across trivial rebases instead?

**Threshold drift**
> With a fixed percentage, this gets harder to meet every time someone goes inactive. Could it scale with *active* membership, with a fallback if it isn't met in time?

**Lesson without an action**
> What's the action here? "Be aware of X" isn't something we can check next time. Is it "test the restore path regularly" or "add a way to force the switch"?
