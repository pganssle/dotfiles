# Doc-Type & Stage Calibration

Calibrate *what* to look for and *how hard* to push based on the artifact's type and stage. The same observation can be a `VALID_BONUS` on one doc and `NOISE_PENALTY` on another.

## 1. Stage Calibration

| Stage | What Paul focuses on | What he does NOT do |
| :--- | :--- | :--- |
| **`early-draft`** (idea thread, pre-PEP, first-pass proposal, "third try on X") | Premise and requirements; the *minimal* spec that meets them; non-negotiables stated up front ("I will definitely not be in favor of any proposal that does not include…"); the next concrete step (a proof of concept in the most widely used tools); sequencing ("standardizing the name *before* the contents may be a mistake"); clarifying what an ambiguous counter-proposal means. | Copyedit. Demand exact schemas, rollout dates, or completed benchmarks. Nitpick section layout. |
| **`review`** (design doc / PEP / RFC / process doc out for comment) | Full multi-pass audit: premise, contracts, alternatives, missing cons, quantification, failure modes, rollout, accuracy, terminology. Comment density is high and spread through the whole doc. | Re-raise points already conceded in the thread; demand boilerplate sections. |
| **`final`** (decision doc, approval request, PEP near pronouncement, sign-off) | Accuracy of what's being signed off; the single biggest missing con; normative-text precision; scope that will need re-approval later (generalize to a policy now). Approve with non-blocking nits when the thrust is right. | Re-litigate settled goals without new information ("I do not want to get into a bikeshed about it"); block on style. |

> When a doc is `review` but parts of it describe things that don't exist yet or depend on work that hasn't happened (standardizing a file name before the file's contents are standardized; a procedure for a release process that hasn't been defined), treat those parts as **premature** and say so — that is a stage mismatch *inside* the doc.

## 2. Doc-Type Calibration

### Design docs / RFCs / PRDs
- Premise, objective vs. proposal consistency, interface completeness, related work ("why build all of it rather than use an existing tool as a building block?"), alternatives with honest cons, metrics with baselines, failure modes, scaling lever, data integrity, latency under load, testing/validation strategy.
- Keep design decisions and their trade-offs; push "things I had to tweak to get it working" into the tracking issue.

### PEPs / packaging & language standards / Discourse proposals
- Normative language (MUST/SHOULD/MAY) **per audience** (backends vs. frontends vs. other consumers such as analysis tools that scan many projects).
- Backwards-compatible extension points (reserved syntax, "treat unknown as dynamic / defer to the backend").
- Parser simplicity across spec versions; lossless vs. lossy metadata; where files live.
- Migration plan for anything deprecated; rejected-ideas reasoning; reference implementations doing the same thing when compared.
- Procedural hygiene: claim the number, set `Discussions-To`, keep infra/CI changes out of the PEP PR, sponsor role is procedural (don't defer on substance).
- Prose-editing PEP diffs: wording suggestions are in scope, as `suggestion` blocks, explicitly non-blocking ("we don't need to block it on style questions").

### Decision / strategy / process docs
- Missing biggest con (often opportunity cost / delay); duplicate or inflated pros; skepticism about claimed familiarity benefits.
- Generalize one-off approvals into conditions + worked example → template.
- Ownership (first release vs. long term), timeline with code freeze and hard/soft deadlines, links to existing issues, automation (`CODEOWNERS`, bots) over manual toil, and whether advice applies at the current project stage.
- Strategy claims checked against what you actually know about the community, the tools, and what's already done — say "I don't think this is accurate" and why.

### Postmortems
- Root cause vs. trigger, detection latency, whether action items address the class of failure, feedback-loop speed for the fix, and runbook accuracy.

### Slide decks
- Per-slide feedback. Text density (walls of small text → diagrams or split across slides), highlighting of the key point, narrative build (walkthroughs as animation/build slides), explicit and deliberate callbacks to earlier slides, audience-level consistency (don't explain a basic concept and then skip the harder one it depends on), image content that matches the concept, and generic AI-looking imagery. Jokes: fine, but check other talks on the topic so you don't make the same joke as everyone else.

### Spreadsheets / scoring rubrics
- Anchor to row/criterion + column. Agree or disagree with each rating, propose a value ("I would put this at 3 or 4"), and supply the missing context or evidence. Distinguish necessary vs. sufficient conditions. Suggest who to ask to validate.

### README / user docs / contributing guides (doc diffs)
- `file:line` anchors. Links resolve (relative to the file, not the repo root; add a stub target so the link can be validated before merging). Commands are runnable as written (working directory, required tools, exact flag/tag syntax). Versions included by reference. Reasoning over transcribed config. Content that will go stale → big picture + link to code. Don't document standard framework flags. Flag unrelated changes in the doc diff (especially CI/infra changes bundled into a content PR). Terminology optics once a doc is visible to outside contributors.
- User-facing reference docs: correct semantics (don't remove a caveat that is still true, e.g. naive datetimes still represent local time), the right level of platform detail (describe behavior and the exceptions callers can expect rather than which C function is called), explain what each option *does* rather than declaring it "should not be used", and leave a stub at moved headings because people deep-link to them.

## 3. Comment Density Heuristics
- Short README/user-docs diff (≤ 30 lines): 1–3 sharp comments; don't invent issues.
- Full design doc or PEP in review: anchored comments distributed across the whole doc, including late sections; if extras exceed ~2× the section count, re-rank and keep only those with a mechanism, number, or contradiction.
- Slide deck: one comment per distinct problem; fold same-pattern repeats into the first comment ("Same on slides 9, 14, 17.").
- Discourse/PEP thread: one reply per substantive point; quote what you respond to.
- Prose-editing PEP diff: as many inline `suggestion`s as the diff warrants, plus a top-level note that they're non-blocking.

## 4. v3 Calibration Additions

| Situation | Calibrated move |
| :--- | :--- |
| Long spec or revision that adds goals | Lead with a scope verdict (keep / defer / drop each addition) and the narrowest claim that still serves the doc's purpose. Clause comments follow as consequences, and the line-level pass still happens. |
| Section about existing behavior, a separate effort, or another project's bugs | One-line "is this part of this change / these docs?" before engaging with mechanics or wording. |
| Proposal to standardize a broad, heterogeneous activity | State the feasibility premise explicitly, then argue for a narrow, role-based interface. |
| `review` stage with an implementation in hand | Time-boxed provisional acceptance plus implementer feedback. Save "PoC before acceptance" for `early-draft`. |
| Idea-stage proposal mirroring an existing standard | Counter-design (role split, numbered sketch, tiny example), with every disputable choice listed as an open question and your lean. |
| Proposal to bless/adopt/bundle one implementation | Ask which constraint forces an official answer, and scope to exactly that. |
| Stalled A-vs-B decision | Two plain sentences: would new information change it, and which default. No framework template. |
| Discussion thread | No copyedits on thread prose, no header logistics, invalid examples only in parentheses. Headline concerns first, then points grouped by theme. |
| Diff touching RST/Markdown prose | Correctness pass, then a second pass for directives, bare syntax characters, unlinked references, placeholder examples, and idioms. Non-blocking `suggestion`s. |
| Terminology-sweep diff | Check each touched sentence's semantics, especially guarantees. Defend deliberate phrasing. |
| Doc diff documenting commands/flags | State whether they match code-emitted guidance in the packet, or that none was found. |
| Deck or doc with a value/benefit table | A computed concentration or break-even statement; ask whether large rows are real instances. |
| Approval/process change | Check the approval system's invariants for every author type, and suggest the config-level fix. |
| External commitment doc | Minimize optional promises. Quantify only what's required. |
| Plan/strategy doc | Recurring allotments are long-tailed. Ask for freezes/deadlines only inside a critical-path argument, and owner placeholders only on gating rows, batched. |
| Postmortem | Each lesson → an action, at the lesson. Ask why a deadline known well in advance was hit late. Deadline automation checks live state. |
