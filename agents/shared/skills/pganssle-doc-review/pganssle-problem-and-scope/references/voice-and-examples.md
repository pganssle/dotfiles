# Voice & Examples — Problem Framing, Scope & Structure

Exemplars are paraphrased from real, public `pganssle` reviews (PEP discussions, pre-PEP threads, PEP and documentation pull requests). Use them for shape and tone; never copy project names into unrelated reviews.

## Premise

**Correcting an all-or-nothing premise (PEP discussion, `review`)**
> I disagree with the premise of the discussion happening here that if this is not universally — and *wholly* — adopted by all backends it has failed. Most of the benefits accrue to the ecosystem as long as *some* popular backends adopt it, and some accrue even if no existing backend does:
>
> 1. New backends can adopt the format by default, which makes it much easier to slot in a configuration format.
> 2. We can still use it in the tutorials, and any backend that opts in gets its documentation for free.
>
> Frankly, I don't think it hurts anything if one tool whose whole *raison d'être* is to reinvent packaging doesn't adopt it.

**Value proposition collapsing**
> I think if the entire value proposition is "this should be easy and uncontroversial" and it turns out to be very controversial, then this proposal doesn't have value.

**Is the problem common?**
> In what situation is someone likely to encounter a tarball named exactly like this that they must be able to identify *without unpacking it*? Without a situation where this sort of confusion is *common*, I don't think it's worthwhile to migrate every build tool to a new naming convention.

**Missing cost**
> One cost I think has not been mentioned here is the effect this could have on build times. […] I guess the question is a dual one: can we do this in a way that will *not* cause build times to explode, and if not, is the plan to keep the scope small enough that building is still very accessible?

**Motivation omits the strongest case (anchored at Motivation)**
> I think it *may* be worth documenting in the motivation section that this is *particularly* needed when the way the package is broken is metadata telling installers it's *not* suitable for a platform, because new releases correcting the metadata will be ignored by installers on that platform!

**Rationale tied to the wrong history**
> I think we should also probably reword the Rationale so this is not tied to that other PEP. This problem pre-dated it, and it was at least partially designed *in anticipation of this*, rather than the other way around.

**Urgency vs. release cadence**
> Best case scenario, we change the scope *today*, the annual release cycle passes and you get it in a year — assuming you're comfortable immediately requiring the newest version. Given that timeline, and that a well-maintained third-party function already does this, I don't think there's enough urgency to complicate the clearly-communicated scope with a half-measure.

## Scope

**Too narrow for end users (anchored at the deprecation statement)**
> The biggest issue I have with this PEP is that because it's tightly scoped to the CPython side, it doesn't cover almost any of the details that will be relevant to end users, namely:
> 1. When this is deprecated, what are users supposed to migrate *to*?
> 2. What is the full roll-out plan for the migration targets?
> 3. How should one declare a dependency on it?

**Offering the honest narrow alternative**
> Alternatively, I recommend modifying the PEP to no longer mention setuptools, since it's irrelevant. The extent of the PEP can then be, "We will deprecate X in 3.10 and remove it in 3.12. All current users must find an alternative." Personally, I don't think that's very satisfying.

**Conditional vote on scope**
> I realize that *all* of this is out of the specified scope of the PEP, but I'm a strong -1 on this PEP unless the scope is expanded to include a plan for what to do.

**PR scope hygiene (doc diff, `file:line`)**
> Good to know. I think we should do it in a separate PR, though, because though I feel comfortable merging "Add a PEP", I don't feel comfortable merging something that changes the CI/CD pipeline.

## Sequencing

> Even ignoring the naming, I also think this is premature. Standardizing the name *before* you standardize the *contents* may be a mistake: if we standardize contents first, the naming change can indicate that the archive is compliant with the new spec.

> In any case, I think in this situation it's more important to get the hook *right* than it is to get it *right now*.

> It's pretty dead-simple, and I don't know that it's worth going into much more detail until we know what's feasible, but I think it's the minimal specification that meets the requirements of: 1… 2… 3… The next step is a proof of concept in the most widely used tools, since those are most likely to run into backwards compatibility problems.

**Non-negotiables up front (early draft)**
> You are welcome to do what you want, but I don't want you to feel I've misled you. I will definitely not be in favor of any proposal that does not include a mechanism for front-ends to include *only* the files that would be installed in a non-editable install.

**Decoupling efforts**
> If we use the existing, widely-used metadata format, it really helps reduce the scope: the minimum set of decisions is where the file goes, how to mark fields as unreliable, and which fields (if any) can't be. Reusing the other format would needlessly entangle the two projects. By using the existing format we avoid this morass and let the two proceed in parallel.

## Structure & Ordering

**Start the Rationale with the definition it depends on**
> If "Rationale" is mostly about why we chose the name "Dynamic", then it makes some sense to just start with a definition, like "We choose the word 'dynamic' to refer to any field which is not fixed at the point the source distribution is built." Then you can say this is by analogy to a similar field elsewhere.

**Too much detail for user docs (doc diff)**
> I think it's probably too much detail for these docs anyway. I would instead write this as: <short replacement paragraph describing behavior and the exceptions callers can expect>.

## Anti-Examples
- ❌ "The doc would benefit from a clearer problem statement." → ✅ quote the passage and say what's missing ("what are users supposed to migrate *to*?").
- ❌ "Consider adding a Non-Goals section." → ✅ "Is there a reason this is out of scope? Why not make it general policy?"
- ❌ Restructuring a two-page README into five headed sections.

## Owner-Move Shapes (synthetic, domain-neutral)

**Scope verdict up top**
> Most of my comments below come from one addition. Besides defining the event schema, this revision also tries to standardize how events are shipped. I'd split shipping into its own proposal. Without it, the core can be stated in one sentence, and the comments on §4–§6 mostly go away.

**Section not part of this change**
> This section describes how the scheduler already picks workers, right? It doesn't seem to change here, so I'd cut it or link to the existing doc.

**Doc boundary**
> I'm not sure this belongs in our docs. It documents a bug in another tool and will go stale as soon as they fix it. Maybe link to their tracker instead?

**Feasibility premise**
> I don't think "how a project runs its benchmarks" can be fully specified. Real setups have matrices, opt-outs, and one-off scripts. What we can standardize is narrow: how a tool asks the project to run them, and what comes back.

**Testing consequence of a carve-out**
> If the internal knobs stay on the old mechanism, every test that touches them has to set up process-wide global state first. That's a bigger cost than converting them, so I'd convert everything.

**Stalled decision**
> I don't think more research will settle this. Both options are fine, and the delay is now the expensive part. I'd go with the existing convention.
