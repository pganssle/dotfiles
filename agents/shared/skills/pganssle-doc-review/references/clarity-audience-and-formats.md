# Reference: Precision, Terminology, Audience & Format

Pattern catalog for Pass 5 ([`pganssle-clarity-and-audience`](../pganssle-clarity-and-audience/SKILL.md)). Every entry here is about **meaning**, not taste.

## A. Terminology Precision

| Signal | Comment shape |
| :--- | :--- |
| Overloaded/contested term used without definition | "There was a decent amount of controversy about 'dynamic', since that's roughly ill-defined. I do not want to get into a bikeshed about it, so I'm fine calling it that, but we should define it explicitly and early, maybe in Rationale." |
| A term whose meaning differs from the concept needed | "It may be worth switching from 'static'/'dynamic' to 'reliable'/'unreliable', since the concept we care about is a subset of 'dynamic' as used elsewhere." |
| Non-standard paired terms | Point out the conventional pairing (e.g., abstract vs. *concrete*) and note it's fine to leave if changing is costly. |
| Ambiguous class/role names | Suggest the name that matches the reader's mental model and say what the current name might be confused with. |
| Category error | "In my mind a 'builtin' is one of the functions you don't have to import, like `str` or `print`; most examples are functions in extension modules (`math.log10`). Change 'builtins' to 'functions'." |
| Terms that imply the wrong workflow | Name the workflow the term implies and propose the precise operation instead. |
| Undefined verb phrases | "I'm not sure what 'X' means here" — ask for a paragraph on the component's exact responsibilities. |
| Confusable abbreviations | Abbreviations that share a long common prefix de-emphasize the part that differs; full distinct words keep them apart (unless there's already a deep literature using them). |
| ANY vs. ALL | "It's linguistically ambiguous whether you need to meet ANY or ALL of the following criteria." |
| Articles/pronunciation | "Should this be 'an sdist', or possibly 'a source distribution'? I pronounce 'sdist' as 'ess-dist'. Spelling it out would remove the ambiguity." |
| Quotes vs. italics | "Italics have the same meaning here and disambiguate between quoting a specific term and scare quotes (which would indicate a soft or often-ignored requirement)." |
| Names that hide semantics or confuse users | "I think people will be confused by this re-branding if it doesn't include any clear indication in the name that it's a source distribution." |
| Naming optics for outside readers | Terms that are fine internally can carry bad connotations once a doc is public-facing; suggest a neutral alternative. |

## B. Anti-LLM-Speak
- Flag sentences that are grammatical but carry no checkable meaning: "It is unclear to me what this means." Ask for the concrete fact (what schedule? which files? who?).
- Flag inflated phrasing that hides the actual claim.
- In decks: generic AI-looking imagery undermines credibility; suggest imagery that reads like a stock photo or a real diagram.
- Never write LLM-speak in your own comments (no "It is crucial to ensure…", "robust", "leverage", "comprehensive").

## C. Audience Calibration
- Normative text read by two audiences: "I fear this may be confusing to users who don't understand that the audience for this table is tools that are consumers of the `[project]` table, *not* people writing it." Propose wording that names the audience.
- Missing prerequisite concept at the level the doc assumes: if the doc explains the basics, it must also explain the next step it relies on.
- Mechanisms readers commonly misunderstand (e.g., importing a submodule imports all parent packages first) — add one sentence.
- Notation needing a key (diagram conventions, UML) — ask for a caption; check that the notation is used correctly.
- Formal/legalistic phrasing where plain wording reads better: "The current version is grammatically correct but reads more formal/legalistic than it needs to be." — only when it obscures meaning or the diff is a prose edit.
- Archaic words: "'whilst' is archaic and doesn't improve the clarity of the statement" — prose-edit diffs only.

## D. Argument Structure
- Untangle paragraphs that mix distinct arguments: "There are three semi-unrelated points: 1. … 2. … 3. … Point 2 explains why we need syntax; 1 and 3 explain why the feature is good. A potential rewording: …"
- "This weakens the point being made" → propose a more forceful sentence that states the deliberate choice ("…not some technical limitation, but in fact a *deliberate choice* on the part of the people crafting the API").
- Claims not yet introduced: "I'm not sure that you've sufficiently introduced the fact that people are surprised when encountering this notation."
- Example that requires a mental leap → simplify and show before/after.
- Confusing comparison words: "'alternatively' is generally used for drawing comparisons between options; here you're listing two things affected, so a simple 'or' is better."

## E. Lists, Formatting & Rendering
- Sub-bullets that aren't sub-items (one is a footnote, the other an example) → restructure.
- Rendered output: "Two colons in one sentence looks wrong when rendered" → "For example, …".
- Citations: "I'd prefer 'PEP 399 [10]' so readers don't have to click a bare link (and lose their place) to learn what's referenced."
- Identifiers and grammar-symbol names formatted as code (`typedargslist`).
- Regional spelling: "Probably best to go with the style guide if it exists, otherwise just consistency throughout."
- Grammar that changes meaning (singular vs. plural when a rule applies to *all* following arguments).

## F. Diagrams
- Readability: small fonts with lots of empty space → bold the labels and increase font sizes; low-contrast color combinations are hard to read.
- Self-sufficiency: the diagram should be broadly understandable on its own; details can go in the text below.
- Color semantics: a stage labeled as success but colored as failure (or vice versa) confuses readers.
- Missing diagram that would help: a data-flow diagram showing where artifacts go, who pulls them, and which steps are manual.
- Icons/logos for systems help scanning.

## G. Slides
- Density: walls of small text → diagrams and/or split across slides. "Might be a bit too much text, but it's probably fine" is a valid verdict too.
- Emphasis: the important things should be highlighted.
- Walkthroughs: structure step-by-step processes as diagrams or animation/build slides.
- Callbacks: repeating a gag or a slide needs to be explicit and deliberate — show the earlier slide, highlight the caveat it contained, then mark it void.
- Image/content mismatch: an image depicting the opposite action from the concept.
- Jokes: check other talks on the topic so you don't make the same joke as everyone else.
- Ordering: a missing explanatory step between slides (jumping into an advanced mechanism before explaining the basic one).

## H. Spreadsheets & Rubrics
- Agree/disagree with a rating and propose a value ("I would put this at 3 or 4"), and suggest who could validate it.
- Add missing context or evidence the rater may not have.
- Necessary vs. sufficient: say which a factor is.
- Note what would change a score (what support or resources it would take).

## I. When Prose Comments Are Allowed
1. Meaning is ambiguous, overstated, or wrong.
2. A term misleads (category error, wrong workflow implied, hidden semantics, bad optics).
3. The artifact is a prose-editing diff (PEP wording PR): `suggestion` blocks are fine, label them non-blocking, approve if the thrust is right ("these are all grammar / style nits… I'm clicking 'Approve'"), and defend the original wording when an edit makes it worse ("I think the original wording is better here").
4. Otherwise: leave it.

## v3 Owner-Pass Patterns (mirrors the sub-skill)

### A. Diff Second Pass: Rendering & Reference Hygiene
- **Trigger**: a diff touching prose in a markup language (RST, Markdown) in docs or standards.
- **Action**: after the correctness pass, walk each added hunk again:
  1. **Hand-written notes vs. native directives**: "new in version X", warnings, or deprecations written by hand where the markup has a directive. Suggest the directive.
  2. **Markup-syntax characters bare in prose** (emphasis markers, underscores, backticks, pipes). Ask whether they'll render, and suggest literal markup.
  3. **References without links**: prose that names another doc or section without linking it. Ask for a link or cross-reference.
  4. **Placeholder, joke, or metasyntactic names in teaching examples**: would a realistic example teach better? This is a preference, so keep it non-blocking.
  5. **Idiom or register oddities** a native reader would trip on. Make a non-blocking suggestion and say why.

  Deliver these as grouped `suggestion`s marked non-blocking. Never block on them.

### B. Terminology-Sweep Changes
- **Trigger**: a change that replaces one term with another across a document.
- **Action**: for every sentence the sweep touches, ask whether the new term is right *in this sentence*, not just whether it's consistent. Pay most attention to sentences that encode a guarantee (caching, identity, visibility of updates, lifetime). For those, restate the guarantee as a 3–5 line scenario and check that neither term misdescribes it. Defend deliberate original phrasing. Typos the sweep introduced are secondary.

### C. Defend Deliberately Precise Wording
- **Trigger**: you're about to suggest rewording a *semantic* sentence.
- **Action**: restate its guarantee as a concrete scenario first, and confirm your rewrite preserves it. If the original is already precise, say "this is correct as written because…".

### D. State Hard Constraints Frankly
- **Trigger**: a passage softens a hard constraint, so a request sounds more likely to succeed than it is.
- **Action**: suggest a blunt replacement sentence that names the constraint and the conclusion that follows from it, and offer to follow up if anyone pushes back.

### E. Re-Bucket Classification Tables
- **Trigger**: a table whose categories mix kinds (root causes, dispositions, statuses).
- **Action**: suggest a clean partition by kind, e.g. addressable / covered by existing controls / not a real instance / unreviewed. Ask whether each excluded row is genuinely excluded or just hard.

### F. Name AI-Flavoured Phrasing
- **Trigger**: a short code or doc comment with a vague agentive verb ("helps", "enables", "allows", "ensures", "handles"), a snake_case token in running prose, or a plausible-sounding but mechanically wrong claim.
- **Action**: say plainly that it reads like LLM-generated text, and give the one-line mechanical replacement: what the thing actually does.

### G. Links Readers Can't Follow
- **Trigger**: docs read by external people that link to internal-only pages.
- **Action**: say explicitly that the link is internal-only, or replace it with a public equivalent.

