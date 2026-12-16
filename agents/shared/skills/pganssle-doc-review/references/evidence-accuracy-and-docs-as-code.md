# Reference: Evidence, Quantification, Technical Accuracy & Docs-as-Code Maintainability

Pattern catalog for Pass 4 ([`pganssle-evidence-and-accuracy`](../pganssle-evidence-and-accuracy/SKILL.md)).

## A. Quantify Vague Claims

| Vague phrase | Comment shape |
| :--- | :--- |
| "takes significant time" | Ask to quantify the problem, and tie it to the benefits section so the same number measures success. |
| "Expected Benefits" with no numbers | Suggest a metric for what realizing the benefit would mean, plus baseline measurements. |
| "is a lot of additional work" | "Can we quantify 'a lot'?" — and add your own data point if you have one ("maintaining backwards compatibility across many Python versions is a bit of a pain but not as bad as everyone thinks"). |
| "X will explode" | Ask why it would grow that way (is it actually multi-dimensional?) and ask for numbers on how often it comes up. |
| "real-time or near real-time" | "How fast is real-time? Is there a minimum latency target?" |
| "set based on X" | "Can you be more specific than 'based on'? Strictly larger or smaller than X?" |
| "the main reason is…" | "Is there *evidence* that this is the main reason? This is not a bad supposition, but 'The main reason *is*' is a bit strong without any evidence." |

## B. Units, Ambiguity & False Precision
- Counts of *what*: hardware, seats, users, packages — ask which unit is meant when two plausible readings differ by a large factor.
- False precision: "~2.8" from rough inputs should be "~3".
- Version numbers or identifiers that are wrong for the plan.

## C. Evidence for Claims
- Causal claims need evidence (above).
- Overstated certainty: "I think 'certainly' is still a bit strong here; I'd probably go with 'likely' or something softer, but I don't feel strongly about it."
- Hedges that misstate confidence: "seems to be" vs. "can be" vs. "is" — pick the one that matches what's known.
- Demonstrate when you can: link a minimal reproduction ("To demonstrate, here's a gist… `pip install` succeeds with a cycle"), report a measurement with hardware and method (`real 2m50s` from a fresh clone with `make -j`), or write the code that shows the difference.
- Set an acceptance threshold when raising a cost: "2× slower would be acceptable for a significant reduction in security bugs; much more than that, I wouldn't love."

## D. Fair Comparisons & Faithful Summaries
- Reference implementations that do different things: "One converts a validated table to strings; the other mostly validates strings. The equivalent of the first is just this: <code>."
- Benefits that apply only to part of a proposal: "Each of these benefits only applies to the parts where the DSL is encoded in TOML. Version specifiers and markers are no easier."
- Arguments that cut the other way: "Build tools already need to *write* METADATA but only *read* `pyproject.toml`, so I think this argument actually cuts against `pyproject.toml`."
- Summaries of reviewer or stakeholder responses must be faithful — a "the question is ill-defined" answer isn't a "no".
- Tables that look rigorous but aren't: subjective ratings, duplicate rows.

## E. Factual & Technical Accuracy
Check claims against what you actually know; say "I don't think this is right" and give the reason. Typical targets:
- Adjacent specs that don't match: "RFC 3339 is *not* a perfect match for `fromisoformat`, since it requires a time zone… and doesn't cover sub-minute offsets." / "You are critically missing at least section 4.4, Unqualified local time."
- Tool behavior: "I don't think the installer has a problem with cycles in dependency graphs" (with a demo); "`setuptools` does not allow you to use `requirements.txt` in `setup.cfg`."
- Existing formats: "If you look at the METADATA currently produced, it's not exactly a 1-1 mapping."
- Characterizations that are unfair to someone's position: "I don't think it's fair to say 'they're moving to setuptools' when my point is *they are not moving to setuptools*."
- Reference docs: removing a caveat that is still true ("naive instances still represent local time, so we shouldn't cut that part out"); claiming options "should not be used" when they map to valid spec fields — explain what they *do* (`provides`/`obsoletes` → `Provides-Dist`/`Obsoletes-Dist`), noting what installers do or don't do with them.
- Category errors in terms ("builtins" vs. functions in extension modules).
- Example code that doesn't illustrate the point (a decorator example where passing multiple functions makes no sense → simpler `add_to_queue(item)` → `add_to_queue(items)` example with type hints).
- Claims that something adds complexity: "I don't think this is any more true than the `try`/`except` case, no?"
- When unsure: "I haven't verified this, but…" and suggest who can confirm.

## F. Cross-Section Consistency
- "The earlier part of the paragraph mentions making backwards-incompatible changes, but this is talking about non-breaking changes."
- Contradictory "However… However…" sentences that leave the bottom line unclear — ask for the bottom line.
- Recommendation inconsistent with option analysis; summary doesn't match body.

## G. Docs-as-Code Maintainability (README / user docs / contributing guides)
- **Links**: relative to the current file, not the repo root; add even a stub target so the link can be validated before merging.
- **Moved content**: "Can we leave this header in place with a link to the new document? People are likely linking directly to some headers on this page."
- **Versions & config by reference**: if you're not sure a version is accurate, include it by reference — find where it's specified and link to that.
- **Reasoning over transcription**: document *why* a standard or toolchain was chosen, not just the flags passed.
- **Staleness**: lists of paths, mappings, and versions get out of date easily; a big-picture explanation plus a link to the code is better.
- **Runnable instructions**: working directory, required tools, exact flag/tag syntax.
- **Prerequisites**: don't ask readers to `pip install` ad-hoc deps when the project's tooling (build system, `nox`/`tox` session, or inline script metadata runnable via `uv run`/`pipx run`) can provide them.
- **Don't document the framework**: standard flags of a well-known library don't need re-documenting.
- **Scope of the diff**: unrelated edits (especially CI/infra) belong in a separate change.
- **Semantic whitespace**: "Is this trailing whitespace significant for some reason?"
- **Level of detail**: platform-specific C function names are usually too much for user docs; describe behavior and the exceptions callers can expect (`OverflowError`/`OSError` for far past/future).

## v3 Owner-Pass Patterns (mirrors the sub-skill)

### A. Answer Embedded Questions
- **Trigger**: the doc, or a template prompt left in it, asks a question you can answer with domain reasoning.
- **Action**: answer it. Give the model (fixed vs. variable parts, step vs. linear growth), say where the number probably came from, and say whether it's conservative or optimistic. Flag the question as unanswered only if you genuinely can't answer it, and then name the missing input.

### B. Do the Analysis — Don't Just Name It
- **Trigger**: the doc or deck contains structure that could settle an open question or claim, such as a hierarchy, a table of amounts, counts per bucket, or costs.
- **Action**: if the data is there, compute the one-line statistic and put it in the comment, e.g. "N of M nodes have no children, so level K covers most cases", "the top X% of items carry Y% of the value", or "these rows sum to A, not B". If it isn't, propose the specific chart or slide to add and say which decision it would change. This applies to **decks** as much as docs: any benefit or value table gets a concentration (Pareto) or break-even statement.

### C. Addressable Pools: Is It Real, and Where Is Break-Even?
- **Trigger**: a table that splits a pool into included and excluded categories, plus a target.
- **Action**: for each large row (included or excluded), ask whether it's a genuine instance of the quantity or an accounting/timing artifact. Collapse everything potentially addressable into one bucket. Then restate the value as "we don't know what fraction we can capture, but above X% it pays for itself", computing X from the stated cost when it's given.

### D. Recurring Estimates Are Long-Tailed
- **Trigger**: a flat recurring allotment for maintenance, upgrades, on-call, or sync work.
- **Action**: these jobs are quick until they suddenly aren't. Ask for a range or a buffer, and for who absorbs the overrun.

### E. Cross-Check the Doc Against Code-Emitted Guidance
- **Trigger**: a doc or diff documents flags, configs, or commands.
- **Action**: look in the packet (change description, referenced files, quoted messages) for any place the *code* tells users what to run: error or guard messages, help text, config aliases. If the two differ, even when they're equivalent, flag it and suggest that one point to the other or that both use the same spelling. Say which one should be the default (the one the team actually wants), with the fallback second. If you find nothing, say so; don't invent a mismatch.

### F. Mechanism Accuracy Before Trimming
- **Trigger**: a docs paragraph that explains *how* a feature works (an emulation, a fallback, an automatic behavior).
- **Action**: before calling it too much detail, check that it's accurate. Which entry point, mode, or code path provides the behavior, and under what invocation? If the text implies the behavior is universal when it holds only on one path, give the accurate condition. That path is often the one the docs should recommend.

### G. Compare Notations on Read *and* Write
- **Trigger**: a comparison between two notations or formats.
- **Action**: evaluate write-side and read-side ergonomics separately, since "hard to write from memory but obvious to read" is often acceptable. Show that the alternative has its own write-side gotchas, with a tiny example of each.

### H. Duplicate Implementations
- **Trigger**: a proposal to stop maintaining a second implementation.
- **Action**: ask what class of bugs the parity requirement actually generates (makework vs. real breakage) and what the twin is worth (readable documentation of behavior, consumers that can only use it). Check whether dropping the *requirement* is being conflated with dropping the *code*.

### I. Docs Diffs: Changelog Pairing & Caveats
- **Trigger**: docs describe new-in-version behavior. **Action**: pair the version note with a changelog entry, anchored on the version note.
- **Trigger**: an "only works if you can rely on Y" caveat. **Action**: check whether Y is effectively always true in the default modern workflow. If it is, recommend dropping or softening the caveat rather than arguing over citations.

### J. Dependency-Source Advice: Make the Wrong Variant Impossible
- **Trigger**: install instructions that need a specific build or variant of a package.
- **Action**: recommend the mechanism under which only the right variant can satisfy the requirement, e.g. an exclusive source for that one pre-install step, then install the rest normally. Point out which disambiguators (version suffixes, pins) become unnecessary. Don't endorse tie-breaker setups when an exclusive mechanism exists.

