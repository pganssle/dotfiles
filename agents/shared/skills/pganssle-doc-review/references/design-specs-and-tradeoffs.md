# Reference: Design Soundness, Spec Semantics, Alternatives & Compatibility

Pattern catalog for Pass 2 ([`pganssle-design-and-tradeoffs`](../pganssle-design-and-tradeoffs/SKILL.md)).

## A. Interfaces & Contracts

| Signal | Comment shape |
| :--- | :--- |
| Behavior claimed that the interface can't support | "For this to work, the component can't be stateless, but I don't see anywhere to store that state in the public interface." (generic shape: name the capability and the missing slot) |
| Extension point with no defined inputs/outputs | "What part do you need to customize to do X? What is the proper output format? The interface seems ill-defined for all the things you're asking it to do." |
| Ambiguous syntax/semantics | "In `def f(x=None, /, y)`, it seems ambiguous whether `f(1)` is valid and equivalent to `f(None, 1)`, or invalid since `y` is not passed. To have an optional positional followed by a required keyword you'd write `def f(x=None, /, *, y)`." |
| Definition stricter/looser than intended | "In this post I use 'static' to mean that once the sdist is built the value is fixed; a `setuptools_scm`-generated version would qualify. The concept we care about is a subset of 'dynamic' as used elsewhere." |
| Function whose contract is being half-widened | "I don't want to *half-change* the contract. Today it parses the output of `isoformat()`; widening it partially means more people hit bugs in production on inputs that happen to be unsupported." |
| Practicality pushing toward fuzzy, implementation-defined behavior | "Failing loudly on common mistakes is an early warning that you're using the function in an unsupported way." |
| Two user populations with opposite needs | "You have two types of users: one wants anything valid parsed, the other wants an *error* if it's not the expected format." Design for both explicitly. |
| Round-trip guarantees misstated | "There is no requirement that strings round-trip str → datetime → str; the only guarantee is the other direction." |

## B. One Canonical Way & Attractive Nuisances
- Two ways to say the same thing → confusion: "Sometimes `x = {version = '>=3.5'}` and sometimes `x = '>=3.5'` — people won't understand they mean the same thing."
- Multiple representations (multiline strings vs. lists) → "pick a single way to do it"; conversion is a trivial utility.
- A second format must clear a high bar: "the existing DSL is simply *not bad enough* to justify the proliferation of a second way of specifying this."
- New concept → new function, rather than overloading an old one.
- Features that make an anti-pattern easy: "This is a workflow we *don't want to be easy* — 'it's hard to achieve this' is a good signal you shouldn't do it."
- Features that undermine a core invariant: "That you could use this field to circumvent the 'everything here is static' requirement is a very strong reason *not* to include it."
- "I don't think it's fair to say complexity doesn't matter because we'll abstract it away with a library anyway." Simple consumers (scripts reading one file) matter.
- Endorsement effects: language-level support will be read as endorsement; consider saying explicitly that it remedies an asymmetry rather than recommending the pattern.

## C. Normative Spec Semantics
- Audience-specific requirements: "Backends MUST error when encountering these until the specification is extended; other parsers SHOULD consider the entire enclosing field dynamic."
- Saying "parsers SHOULD raise" can defeat the purpose of a forward-compatibility hook.
- Set a floor, leave policy: "An implementation MUST ignore yanked releases if the constraints can be satisfied otherwise, and MAY refuse a yanked release even if the request then cannot be satisfied."
- Literal reading: "Taken literally, this would allow writing invalid values into a field marked Dynamic. Maybe: '…no restrictions are placed on its value — so long as it is otherwise valid…'."
- Unspecified location/format: "It's not clear where the metadata file is supposed to go. Is this `PKG-INFO`? A new `.dist-info/METADATA`?"
- Who the text is for: "This may confuse users who don't understand the audience is tools consuming the table, not people writing it."
- Granularity: per-release vs. per-file semantics should match the dominant use case ("bad metadata" applies per-release).

## D. Extensibility & Backwards Compatibility
- Reserve syntax for the future: "Ending the text with square brackets is reserved for future modifications."
- Declare future extensions backwards compatible up front: "If we ever expand the field so the current form is a strict subset, it will use an inline table, and we'd like that to be considered a backwards-compatible change."
- Prefer encodings that keep parsers version-agnostic; show both parsers in code (marking `Static` vs. `Dynamic`).
- Lossless over lossy when cheap: "This whole PEP was necessitated by the lossy nature of the existing metadata; I'm inclined to go lossless."
- Whitelists that make existing behavior invalid: leave the trade-off to backends; "random projects will show up a year or two in and say 'We were never consulted and it breaks our workflow!'"
- In-place upgrades and progressive enhancement over a parallel new format: "We'll have made a grave mistake if someone feels the need to generate both an old-style and new-style artifact."
- Names and file extensions carry semantics: a rebrand that hides "this is a source distribution" means users won't realize installing it executes code, and may stop shipping the other artifact.
- Demonstrate compatibility concretely with before/after examples (e.g., a METADATA block before and after the new field).

## E. Alternatives & Option Analysis
- Use what exists: "I have seen no objections to using the third-party function other than 'but it's in a third-party library', which is not a great justification" / "I think your problem is more of a deployment problem and you should use a caching server like `devpi`."
- Building blocks vs. new format: reuse a format tools must already read *and write* rather than inventing one they'd only have to read.
- What do peers do? Ask, and ask for links to their designs.
- Enumerate concrete options with a stated preference ("Option 3 is a bit overboard, and Option 2 is much better than the current mechanism").
- Offer the minimum acceptable fallback: "At the very least, I think we should use `{distribution}-{version}.sdist.{tar.gz|zip}` or something of that nature."
- Honest characterization: separate code burden from infrastructure burden; re-list real cons including unknowns with an action item; adjust ratings with reasons.
- Subjective comparison tables and duplicated pros: say so.
- Missing biggest con — often opportunity cost or a cost the audience cares about (build times, contributor friction).
- Pin vs. latest is a design choice, not an incident: pin to a known-good version and deliberately update after testing.

## F. Tooling & Workflow Design
- Absorb toil with automation: "Have a bot apply the formatting for you. The end user doesn't need to *do* anything"; "we're wasting people's time on something a computer will do."
- But beware tools that force fragile workarounds (warnings you can't silence without triggering other warnings); provide narrow escape hatches that also make deviations auditable.
- Keep build/infra changes out of content PRs; route reviews automatically (`CODEOWNERS`) rather than by convention.
- Process workflows: differentiate by *what needs to change*, not by contributor familiarity; prefer industry-standard tooling that outside contributors already know.

## v3 Owner-Pass Patterns (mirrors the sub-skill)

When you disagree, design. Top-down verdicts are *added to* the line-level semantic pass, never a replacement for it.

### A. Counter-Design by Role Decomposition
- **Trigger**: you disagree with a design, or a proposal mirrors an existing standard in a new domain.
- **Action**:
  1. Name the existing standard's role split.
  2. Map the new domain onto it: which component does what, where each one runs, and what crosses each boundary in what format.
  3. Give a short numbered protocol sketch with a tiny example.
  4. List **every point where you made a choice a co-designer could reasonably dispute** as an explicit open question. Typical ones are where each component must be installed or run, how work or context crosses into a component that isn't running there, and which side owns selection and configuration. Never resolve one silently inside the sketch.
  5. Say which way you lean on each.

### B. Stopgap-Cost Checklist
For any temporary, shim, or "simplest thing" interim mechanism:
1. Is there already a workaround? Then this is a *second* one. Name the existing one and say why it's enough for the interim.
2. How many times will users see behavior change before the end state?
3. What is the messaging cost during a migration people are already struggling with?
4. Is designing the stopgap more work than a proof of concept of the real design?

### C. Should This Procedure Exist?
- **Trigger**: a new runbook step, workaround, or contributor-guide procedure.
- **Action**: ask at least one of these. Is there a more standard path that makes the step unnecessary, ideally one where review and approval stay visible? What root-cause configuration change would remove the trigger? Does it belong in internal/maintainer docs? For approval steps, also run the approval-invariants check in [`pganssle-risks-and-rollout`](../pganssle-risks-and-rollout/SKILL.md).

### D. Normative Rules vs. the Escape Hatch's Motivating Case
- **Trigger**: a MUST/MUST NOT restricts a field or behavior, and the doc (or the discussion it summarizes) has an escape hatch.
- **Action**: check whether the doc cites *that same field or behavior* as the motivating case for the escape hatch. If it does, ask pointedly whether the rule forbids exactly what the escape hatch was created for. Don't recast it as a terminology or migration note.

### E. Two Signals for One Condition
- **Trigger**: an API or reference doc names two signals for one condition, e.g. a sentinel return value plus an error indicator, a status flag plus an exception, or a null result plus a log line.
- **Action**: ask whether they're equivalent and exhaustive. Can one occur without the other? Is a partial or half-initialized state possible?

### F. Method Consistency
- **Trigger**: any downstream section (data model, artifact names, ordering, test plan) of a doc that chose a method or architecture class.
- **Action**: write the chosen method in one line and check each artifact against it. If an artifact is described in terms of a *different* method class, suggest renaming or reordering it and stating its real role. Never argue from a framing the doc's own method rules out.

### G. Complete the Option Set; Check Mechanism Fit
- **Trigger**: options for scaling a repeated, boilerplate-heavy pattern. **Action**: ask whether a helper or factory that generates the boilerplate is missing from the list.
- **Trigger**: the doc names a well-known mechanism (plugin registry, extension point, hook, feature flag). **Action**: check what the mechanism is *for*, e.g. cross-package discovery, in-process dispatch, or runtime toggling. If the doc applies it outside that scope, say so with the reason, not just "this looks off", and name the mechanism that fits.

### H. Private or Discouraged Interfaces
- **Trigger**: docs label an interface private or discouraged.
- **Action**: ask whether some legitimate task can *only* be done this way, and whether consumers in other languages or using FFI can use the "preferred" interface. Weigh that against committing before a redesign exists. Endorsing the narrower scope for now is a valid conclusion.

### I. Standard Tooling Over Bespoke Parity
- **Trigger**: a doc recommends adopting the standard external tool or workflow.
- **Action**: support it. Don't argue that it "undersells" parity with internal tooling, don't doubt reports that experienced users prefer the standard tool, and don't recommend bespoke bridging tooling.

