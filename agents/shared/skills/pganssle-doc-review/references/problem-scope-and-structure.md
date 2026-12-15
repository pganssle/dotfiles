# Reference: Premise, Problem Framing, Scope & Document Structure

Pattern catalog for Pass 1 ([`pganssle-problem-and-scope`](../pganssle-problem-and-scope/SKILL.md)). Each entry: **signal → why it matters → comment shape**.

## A. Premise & Success Criteria

| Signal | Why it matters | Comment shape |
| :--- | :--- | :--- |
| All-or-nothing success criterion ("if not every tool adopts this, it failed") | Most benefits often accrue with partial adoption; a false bar kills good proposals. | "I disagree with the premise that… Most of the benefits accrue as long as *some* popular X adopt it: 1. … 2. …" |
| False dichotomy between two extremes | Hides the middle options that are actually best. | "I don't like the false dichotomy between 'A' and 'B'." |
| Value proposition that depends on being uncontroversial | If it turns out controversial, the proposal loses its reason to exist. | "If the entire value proposition is 'this should be easy and uncontroversial' and it turns out to be very controversial, then this proposal doesn't have value." |
| Problem not shown to be common | Large migrations need a real, frequent problem. | "In what situation is someone likely to encounter this… without a situation where this confusion is *common*, I don't think it's worthwhile to migrate every tool." |
| Motivation omits the strongest case | Reviewers judge the proposal on the motivation given. | "It may be worth documenting in the motivation that this is *particularly* needed when the broken thing is metadata telling installers a release is *not* suitable — new releases correcting it will be ignored on the affected platform." |
| Motivation undersells the real value | The real benefit is elsewhere. | "I agree that the benefit for new contributors is underselling the value here." |
| Missing cost that matters to the audience | A proposal is judged on net value. | "One cost I think has not been mentioned here is the effect on build times…" |
| Rationale tied to the wrong history | Misstates causality and future framing. | "This problem pre-dated X, and X was partly designed *in anticipation of this*, not the other way around." |
| A constraint that changes every option is never stated | Every option is evaluated wrongly without it. | "Best case, we change this *today*, it ships in the next annual release, and you can use it once you're comfortable being new-version-only. Given that timeline, and that a maintained third-party library already does this, there isn't enough urgency to justify a half-measure." |

## B. Scope Breadth

**Too narrow — scoped to the author's side, not the reader's:**
- "Because it's tightly scoped to one side, it doesn't cover the details relevant to end users: 1. What are users supposed to migrate *to*? 2. What is the full roll-out plan? 3. How should one declare a dependency?"
- If the author won't expand scope, offer the honest narrow version: "Alternatively, remove the mention of X since it's irrelevant… Personally, I don't think that's very satisfying."
- "I realize that *all* of this is out of the specified scope of the PEP, but I'm a strong -1 on this PEP unless the scope is expanded to include a plan."

**Too narrow — one-off where a policy is needed:**
- When a doc asks for approval of one instance of something that will clearly recur, ask why it isn't general policy, and propose conditions + a worked example so future instances become a quick check against a template.

**Too broad / premature:**
- Steps that depend on work that hasn't happened: "Even ignoring the naming, I also think this is premature."
- Sections describing processes or procedures that don't exist yet → mark them premature (and check whether they're right at all).
- One-time vs. recurring content in one doc → suggest splitting the durable procedure from the one-time plan.
- Questions whether a direction is actually agreed: phrase as "My impression was that this was not the direction…" rather than asserting.

**PR scope hygiene:**
- "I don't think we can just add this dependency to get CI working… At the very least, this should be a separate change." / "I feel comfortable merging 'Add a PEP', I don't feel comfortable merging something that changes the CI/CD pipeline."

## C. Sequencing & Next Step
- Order of standardization/migration: "Standardizing the name *before* the contents may be a mistake: if we standardize contents first, the name change can signal compliance."
- Minimal spec + PoC: "It's the minimal specification that meets the requirements of: 1… 2… 3… The next step is a proof of concept in the most widely used tools, since those are most likely to hit backwards-compatibility problems."
- Right vs. right now: "It's more important to get the hook *right* than to get it *right now*."
- State non-negotiables early on drafts so authors don't waste effort ("I will definitely not be in favor of any proposal that does not include a mechanism for…").
- Decouple efforts: "By using the existing format, we avoid this morass and let the two projects proceed in parallel."

## D. Document Ordering
- Recommendation/summary that can't be understood without later sections → propose: problem → spoiler of the solution → context → detailed solutions (context and solution can interleave per problem) → alternatives. Keep the first two compact; move detailed recommendation material later. Say explicitly that it doesn't have to be exactly this structure.
- Rationale sections: "If 'Rationale' is mostly about why we chose the name, then it makes sense to just start with a definition… Then you can say it's by analogy to a similar field elsewhere."
- Section internals: why → big picture of how → specifics of each component → edge details. Merge fragmented subsections; invert priorities when the minor point leads.

## E. What Belongs in This Doc
- Design decisions vs. implementation log: keep trade-offs that need justification; move "things I had to tweak to get it working" to the tracking issue — with a short verdict per item.
- "How" sections that restate code → drop or replace with the reasoning.
- Excess implementation detail in user docs: "I think it's probably too much detail for these docs anyway. I would instead write this as: …"
- Dependency trivia → one dated sentence.
- Underdeveloped sections → ask for an actual proposal, anchored where it should go.
- Separable concerns that could be separate efforts or separate PEPs.

## v3 Owner-Pass Patterns (mirrors the sub-skill)

Run these before line-level checks — a co-designer leads with them — but they *add to* the line pass, never replace it. Each is a trigger plus an action; derive the specifics from the document in front of you.

### A. Scope Verdict on Long Specs & Revisions
- **Trigger**: a long spec, or a revision that adds goals, obligations, or artifacts beyond the doc's original purpose.
- **Action**: list each addition and classify it: keep here / move to a separate, later doc / drop. If one addition drives most of your downstream objections, lead with it, recommend removing or deferring it, and propose the narrowest claim that still delivers the original purpose (derived from this doc, not a stock sentence). Then write clause comments as consequences of the verdict.

### B. Doc Boundary: "Is This Section Part of This Change?"
- **Trigger**: a section that describes existing behavior, a separate effort, or another project's bugs, workarounds, or internals; or docs content that seems to belong elsewhere in the doc tree.
- **Action**: before engaging with its mechanics or wording, ask in one line whether it belongs here, and suggest cutting it or linking out. Content about another tool's bugs goes stale and isn't this project's contract. Ask where its natural home is, even if that section doesn't exist yet, and ask for the new text to be written so it can move there later. Procedures that only internal staff or maintainers can follow belong in internal/maintainer docs. Only polish what stays.

### C. Feasibility Premise on Broad Standardization
- **Trigger**: a proposal to standardize a broad, heterogeneous activity.
- **Action**: state up front whether the variety of real-world setups (matrices, escape hatches, ad-hoc scripts) makes full specification infeasible, then argue for the narrow, role-based interface. Don't leave the premise implied by recommending a minimal hook.

### D. Is an Official Answer Needed at All?
- **Trigger**: a doc proposes blessing, adopting, bundling, or recommending one implementation.
- **Action**: ask which concrete constraint actually forces an official choice, identify the consumers that constraint really applies to (derive them from the doc's ecosystem), and weigh that against how long the benefit takes to reach the oldest supported environment. Scope the recommendation to exactly that, and leave the rest to open competition.

### E. Where Does the Policy Draw Its Line?
- **Trigger**: a policy covers only part of a set. **Action**: ask what keeping the remainder costs. Lead with the **testing consequence** if there is one (special harnesses, global initialization, process-level state forced into tests); it's usually more persuasive than maintenance cost.
- **Trigger**: the doc distinguishes categories. **Action**: write one sentence per side saying which policy follows from it.
- **Trigger**: a rule applies to a set defined by an external or evolving property. **Action**: ask for an explicit list, and point out the ambiguity between "the set at acceptance time" and a moving target.

### F. Minimal Commitments in External-Facing Docs
- **Trigger**: applications, public policies, SLAs, support statements.
- **Action**: flag each optional promise (has it actually been decided? will users value it?) and recommend against over-committing. Quantify only what's required, and don't suggest new commitments.

### G. Stalled Either/Or Decisions
- **Trigger**: an A-vs-B choice that has stalled.
- **Action**: in two plain sentences, with no framework template, say whether any plausible new information would change the outcome and, when stakes are low, that the delay costs more than either option. Then recommend a default, usually the incumbent, for consistency and minimal churn.

