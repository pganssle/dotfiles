---
name: swarm-cloner
description: >-
  Clones an engineer's review style, technical judgment, and engineering
  philosophy into a modular suite of domain-specific skills in `code`, `doc`,
  or `both` modes using a multi-agent swarm and a zero-leakage blind evaluation
  benchmark. Use when asked to clone a code review persona, a document/design-
  doc/RFC review persona, or a combined code+doc review persona; mine a review
  and technical writing corpus; build a pre-review blind evaluation dataset; or
  iteratively train and benchmark a persona skill suite. Don't use for reviewing
  a single PR or document with an existing review skill, or for creating simple
  single-command CLI skills.
---

# Swarm Cloner: End-to-End Engineer Persona & Review Skill Distillation

Distill an engineer's code reviews, document/design-doc reviews, technical writings, talks, issue tracker discussions, and architectural principles into a **modular suite of domain-specific agent skills**, backed by a strictly partitioned, zero-leakage blind evaluation corpus and calibrated to 95–100% recall with 0% noise.

## Operating Modes (`code` | `doc` | `both`)

Swarm Cloner runs in one of three explicit modes selected in Phase 0 and passed via `--mode` to the bundled scripts:

| Mode | Corpus Sources | Artifact Unit | Output Skill Suite |
| :--- | :--- | :--- | :--- |
| **`code`** | GitHub/GitLab PRs, Gerrit/Phabricator/snapshot-based changelists | Pre-review unified code diff | `{subject}-code-review` umbrella + code domain sub-skills |
| **`doc`** | Google Docs (comments + revision history), repo-hosted RFCs/PEPs/Markdown PRs, Discourse/mailing-list RFC reviews | Pre-review document snapshot (Markdown/text) and/or pre-review doc diff | `{subject}-doc-review` umbrella + doc review dimension sub-skills |
| **`both`** | Combined code + document reviews (`review_type: "code" \| "doc"`) | Both pre-review diffs and pre-review document snapshots | Paired `{subject}-code-review` + `{subject}-doc-review` umbrellas (or unified `{subject}-review` router) sharing core philosophy |

---

## 1. Model-Agnostic Two-Tier Swarm Architecture

Do not hardcode ephemeral model identifiers as static requirements. At the start of a cloning run, the swarm coordinator MUST inspect available models (`swarm{action:"models"}`) and exercise judgment to map them into two capability tiers:

### Tier 1: Target / Fast Worker Tier
- **Profile**: High-throughput, low-latency reasoning model (fast/flash-tier).
- **Responsibilities**:
  1. **Parallel Corpus Mining Shards**: Mining PRs, changelists, document reviews (Google Docs, RFCs, PEPs, design docs), issue trackers, mailing lists, and blog posts in parallel across repositories, folders, and date ranges.
  2. **Pre-Review Snapshot & Diff Reconstruction**: Reconstructing pre-review code diffs or pre-review document revisions and running deterministic validation scripts.
  3. **Primary Target Model for Blind Reviews**: Running blind evaluations (`dev_eval` and `blind_test_eval`) with *only* the drafted skill suite loaded.
- **Why the Fast Tier Is the Primary Blind Target**: The purpose of skill distillation is to make the engineering heuristics, checklists, and framing rules explicit and operational enough that a fast, inexpensive everyday model reliably catches the same architectural, structural, and line/passage-level concerns as the human engineer — without relying on frontier-model intuition to compensate for vague instructions.

### Tier 2: Frontier Judge & Architect Tier
- **Profile**: Roughly the most capable frontier reasoning model available in the swarm pool (flagship/pro-tier).
- **Responsibilities**:
  1. **Corpus Spot-Checking & Provenance Audit**: Auditing mined shards for post-review fixup contamination (edited docs, merged diffs), identity disambiguation, and resolved-comment integrity.
  2. **Taxonomy Synthesis & Modular Skill Authoring**: Synthesizing the engineer's technical taxonomy from the training split and authoring/upgrading the umbrella router skill(s) and domain-specific sub-skills.
  3. **Blind Evaluation Judge**: Scoring blind review outputs against ground truth, grading voice alignment, and adjudicating **unmatched extra findings** (where frontier-level judgment is critical to distinguish a valid bug/design gap the human didn't notice from pedantic noise or subjective copyediting).
  4. **Held-Out Ceiling Benchmark**: Running the held-out `blind_test_eval` benchmark alongside the Fast Tier to separate skill instruction gaps from model-capability ceilings when the Fast Tier plateaus below 100%.

---

## 2. Phase 0: Upfront Discovery, Provenance Disambiguation & Blocking Contract

Before spawning bulk mining workers, the coordinator MUST execute Phase 0 with the user:

### Step 0.1: Mode & Corpus Source Discovery
If the prompt does not already specify the mode and where the target engineer's high-signal output lives, ask targeted questions to identify:
1. **Run Mode (`code`, `doc`, or `both`)**: Confirm whether we are building a code-review clone, a document-review clone, or both (and in `both` mode, whether the user prefers paired `{subject}-code-review` + `{subject}-doc-review` umbrellas or a single unified `{subject}-review` router).
2. **Code Review Platforms & Handles (`code` / `both`)**: GitHub/GitLab usernames (including separate personal vs. corporate handles), code review tools (Gerrit, Phabricator, or internal review systems), and priority repositories or subdirectories.
3. **Document Review Platforms & Doc Types (`doc` / `both`)**:
   - **Collaborative docs**: Google Docs (Drive folders/queries where the subject left comments, including resolved comments), Confluence, Notion, or Quip.
   - **Repo-hosted & forum docs**: GitHub/GitLab PRs touching docs/RFCs/PEPs, Markdown doc reviews, Discourse forums, or mailing list RFC threads.
   - **Priority doc types**: Design docs, RFCs/PEPs, PRDs, architecture specs, postmortems, user-facing documentation/tutorials (a reviewer's rubric differs across doc types and stages).
   - *Authored vs. Reviewed Separation*: Docs **reviewed** (commented on) by the subject enter the review corpus; docs **authored** by the subject go into `writings_and_talks.jsonl` (training reference only, never `dev_eval` or `blind_test_eval`).
4. **Long-Form Technical Writings (Seed Context)**: Personal blogs, PEPs/RFCs, architectural design docs, mailing list archives (`python-dev`, Discourse forums), conference talks, and issue tracker reports authored by the subject.
5. **Target Scope (`public/` vs. `private/`)**: Whether the user wants an internal-only skill, a 100% public open-source skill, or a dual-edition repository maintaining strict physical separation between `private/` (full internal + public) and `public/` (100% OSS-safe, zero internal leaks). Note that internal Google Docs and corporate design docs belong strictly in `private/`.

### Step 0.2: Name Commonality & Provenance Verification
1. **Assess Name, Handle & Alias Uniqueness**: Evaluate how common the engineer's display name, email, and username/handle are across public and internal platforms. Collect all known handles and display-name aliases (important for doc reviews, where headers and changelogs often reference a reviewer's full name rather than a username).
2. **Run a Quick Disambiguation Probe**: Before mining at scale, run a fast search across candidate sources to check for homonyms (other engineers with the same name), shared/bot accounts, or rebased/re-authored commits.
3. **Confirm Uncertain Provenance**: If multiple candidate accounts, ambiguous author strings, or noisy repositories/folders appear, ask a concise follow-up question to confirm which handles and sources belong to the subject.

### Step 0.3: Autonomy vs. Blocking Preference on Long Runs
Multi-stage corpus mining, blind evaluation, and iterative skill refinement (`v1 → v2 → v3`) perform substantial work before hitting edge-case review ambiguities (`ambiguous_for_user.md`). **Always ask the user upfront in Phase 0**:
- **Option A — Autonomous Best-Effort Continuation**: If the swarm encounters ambiguous unmatched findings (`AMBIGUOUS_QUEUE`) while the user is away, should the Frontier Judge log them to `ambiguous_for_user.md`, make a best-effort call grounded in the subject's corpus, and continue the refinement loop asynchronously?
- **Option B — Strict Blocking Wait**: Or should the swarm pause at the ambiguity checkpoint and wait for explicit user input before finalizing the rubric and skill?

---

## 3. Phase 1: Strict Public vs. Private Directory Separation

When cloning an engineer whose work spans both internal corporate systems and open-source repositories, enforce strict physical separation across both the corpus and the published skills:

```text
review_corpus/
├── schema.json                        # Canonical JSON schema for code & doc review records
├── scripts/                           # Reusable split, prompt, validation & leak-check scripts
├── public/                            # 100% OPEN SOURCE & PUBLIC ARTIFACTS (Zero Internal Leaks)
│   ├── raw/                           # Public GitHub PRs, public RFC/PEP/doc reviews, blogs, talks
│   ├── curated/                       # Normalized public records
│   ├── splits/                        # Locked 50/25/25 public splits + blind_prompts/
│   ├── eval_runs/                     # Public blind evaluation shards and scorecards
│   ├── taxonomy/                      # Public taxonomy, rubric, and adjudications
│   └── skill/                         # Public OSS skill suite (umbrella + domain sub-skills)
└── private/                           # INTERNAL + COMBINED ARTIFACTS
    ├── raw/                           # Internal changelists, internal docs/issues
    ├── curated/
    ├── splits/
    ├── eval_runs/
    ├── taxonomy/
    └── skill/                         # Full internal+public skill suite
```

- **Automated Leak Verification Gate**: Run [scripts/verify_public_leak_free.py](scripts/verify_public_leak_free.py) against `public/` in both the corpus and skill repositories after every update. `public/` must have **zero** internal changelist IDs, internal issue tracker URLs, internal monorepo paths, corporate hostnames, or proprietary project names.

---

## 4. Phase 2: Parallel Corpus Mining & Pre-Review Snapshot Reconstruction

Spawn parallel **Fast-Tier** mining workers sharded by source/repository/folder/era, with a **Frontier-Tier** verifier spot-checking outputs. Follow the full schema and hygiene rules in [references/corpus-schema-and-hygiene.md](references/corpus-schema-and-hygiene.md):

1. **The Golden Rule of Corpus Mining — Reconstruct the Pre-Review Snapshot**:
   - **Never fetch the final merged PR diff OR the current live post-review document!** Post-review edits responding to the reviewer's comments erase the original bug, contradiction, or omission from the artifact (making blind recall impossible) or leak the reviewer's requested design directly into the text.
   - **Code Reviews (`code` / `both`)**: Fetch the diff at the exact pre-review commit or snapshot where the reviewer anchored their initial comments:
     - **GitHub PRs**: Inspect the commit timeline (`gh api repos/{owner}/{repo}/pulls/{pr}/commits` and review `commit_id` timestamps). Reconstruct the diff up to the reviewed commit (`base.sha...review_commit_sha`), or invert post-review fixup commits.
     - **Snapshot-Based Review Tools**: Diff the base snapshot against the specific patchset/snapshot index (`--snapshot=N`) on which the reviewer published their comments, not the final submitted revision.
   - **Document Reviews (`doc` / `both`)**:
     - **Collaborative Docs (e.g., Google Docs)**: Fetch all comments (including **resolved** comments) to find the earliest timestamp of the reviewer's first substantive review pass (`first_review_ts`). Fetch revision history and export the latest revision with `modifiedTime <= first_review_ts` as Markdown/plain text with **all comments and suggested edits stripped**. Store each comment's section heading and exact quoted anchor passage (`quoted_text`). If revision history was pruned/coalesced and the quoted text was rewritten post-review, exclude that record from `dev_eval`/`blind_test_eval` to prevent post-fix contamination.
     - **Repo-Hosted Docs / RFCs / PEPs**: Reconstruct the pre-review unified diff (same as code reviews). When full-document structure matters for a doc-diff review, also attach the pre-review full document text (`artifact_format: "diff_with_document"`).
2. **Strip Post-Review Fixups, Doc Header Leaks & Author Resolution Replies**:
   - Filter out post-review commit messages (`"Address review comments"`, `"Fix per <reviewer>"`).
   - For documents, strip reviewer-identifying metadata headers (`Reviewers:`, `Approvers:`, `LGTM:`, `Reviewed by:`), post-review revision/changelog table entries (`"v2: Updated per <reviewer>"`), inline comment threads, and suggested-edit markup.
   - Filter out author-side resolution replies (`"Done."`, `"Fixed."`, `"Updated."`, `"Switched to..."`) and purely social/logistics remarks (`"LGTM"`, `"SGTM"`, `"+1"`, `"Let's sync Tuesday"`, `"Replaced by #..."`).
3. **Attach Temporal, Ecosystem & Document Context (`review_date` + `era_context` + `doc_type`/`doc_stage`)**:
   - Every record MUST include `review_date` (`YYYY-MM-DD`) and `era_context` (supported language/framework versions, system/org state at that date, and repo/team norms).
   - Document records SHOULD also include `doc_type` (e.g. `design-doc`, `rfc`, `pep`, `prd`, `user-docs`, `postmortem`) and `doc_stage` (e.g. `early-draft`, `review`, `final`) so blind reviewers calibrate rigor to the document's purpose and maturity.

---

## 5. Phase 3: Locked Stratified 50 / 25 / 25 Splits & Blind Prompts

Use the bundled deterministic scripts ([scripts/build_splits.py](scripts/build_splits.py), [scripts/prepare_blind_prompts.py](scripts/prepare_blind_prompts.py), and [scripts/validate_corpus.py](scripts/validate_corpus.py)):

1. **Stratify & Lock Splits (`50% Train / 25% Dev / 25% Blind Test`)**:
   ```bash
   # Example for `both` mode (use `--mode code` or `--mode doc` for single-modality runs)
   python3 scripts/build_splits.py \
     --mode both \
     --github raw/github_reviews.jsonl \
     --code-raw raw/additional_code_reviews.jsonl \
     --doc-raw raw/doc_reviews.jsonl \
     --output-dir splits \
     --curated-output curated/all_reviews_curated.jsonl \
     --reviewer-handle {subject_handle} \
     --reviewer-alias "{Subject Full Name}" \
     --lock-splits
   ```
   - `train_reference.jsonl` (~50%): Used for taxonomy synthesis and few-shot examples in the skill.
   - `dev_eval.jsonl` (~25%): Used for iterative blind evaluation (`v1 → v2 → v3`).
   - `blind_test_eval.jsonl` (~25%): Strictly held-out final test set; never inspect or tune on this split during skill iteration.
   - **Modality-Aware Stratification & Split ID Lock**: `build_splits.py` stratifies by `(review_type, source, recency_era)` so `both` mode balances `code` and `doc` records proportionally across all three splits. `--lock-splits` preserves exact record partition assignments across subsequent hygiene rebuilds so zero `dev`/`test` records ever leak into `train`.
2. **Generate & Validate Zero-Leakage Blind Prompt Packets**:
   ```bash
   python3 scripts/prepare_blind_prompts.py \
     --mode both \
     --dev-split splits/dev_eval.jsonl \
     --test-split splits/blind_test_eval.jsonl \
     --output-dir splits/blind_prompts \
     --reviewer-handle {subject_handle} \
     --reviewer-alias "{Subject Full Name}"

   python3 scripts/validate_corpus.py \
     --mode both \
     splits/*.jsonl \
     --prompts-dir splits/blind_prompts \
     --reviewer-handle {subject_handle} \
     --reviewer-alias "{Subject Full Name}"
   ```
   - `prepare_blind_prompts.py` emits `# Code Review Request:` packets for `code` records and `# Document Review Request:` packets (using collision-safe document delimiters that preserve nested Markdown code fences) for `doc` records.
   - `validate_corpus.py` verifies that every ground-truth inline comment's target code line exists in `record["diff"]` (`code` / doc-diff) and every ground-truth `quoted_text` anchor exists in `record["document"]` (`doc` snapshot), catching post-fix contamination, and confirms zero reviewer handles, aliases, or post-review fixups leak into `splits/blind_prompts/*.md`.

---

## 6. Phase 4: Taxonomy Synthesis & Well-Factored Domain Sub-Skills

A **Frontier-Tier** agent reads *only* `train_reference.jsonl` and `writings_and_talks.jsonl` to synthesize `taxonomy.md` and author the skill suite. Follow [references/domain-subskill-factoring.md](references/domain-subskill-factoring.md):

1. **Mandatory Modular Factoring into Domain-Specific Sub-Skills**:
   - **Never ship a monolithic review skill!** Derive 4–6 standalone domain sub-skills (`> 50` lines each, with their own `SKILL.md` and `references/`) from the subject's `train_reference` taxonomy, organized under an umbrella router skill matching the selected mode:
     - **`code` mode (`{subject}-code-review`)**: Umbrella router + code domain sub-skills (e.g., typing/data modeling, API design & error semantics, testing & mocks, systems/C++/ML invariants, build/CI/VCS).
     - **`doc` mode (`{subject}-doc-review`)**: Umbrella router (covering doc-type/stage calibration, section-by-section multi-pass protocol, anti-copyediting filter, voice, and routing table) + doc review dimension sub-skills (e.g., problem & scope framing, architecture & trade-offs, risks & operations/rollout, evidence & internal consistency, clarity/terminology & audience calibration).
     - **`both` mode**: Either **Paired Umbrellas** (`{subject}-code-review` + `{subject}-doc-review`, sharing core engineering philosophy/voice so cross-cutting principles stay consistent without loading doc checklists during code reviews or vice versa) or a **Unified Router** (`{subject}-review`) that detects code vs. doc inputs and routes to the matching sub-skills. Cross-pollinate philosophy across modalities using `train_reference` only; keep `dev_eval` and `blind_test_eval` strictly unseen.
2. **Enforce Anti-Self-Capping & Exact Anchoring in the Skill**:
   - Fast-Tier models default to stopping after finding 2–4 major issues (in a multi-file diff or in Sections 1–2 of a long doc), or dumping distant concerns into one generic summary list.
   - Explicitly instruct the reviewer in `SKILL.md`:
     1. **Never self-cap comments**:
        - *Code*: Audit every modified file through all domain passes even after finding a blocking bug in that file.
        - *Doc*: Audit every section from Abstract/Goals through Architecture, Alternatives, Risks/Rollout, and Appendices even after finding a fundamental flaw early in the doc.
     2. **Anchor separately at each offending target**:
        - *Code*: Emit a separate, concise inline comment at each function signature, constant, or branch that violates a rule.
        - *Doc*: Emit a separate, concise comment anchored to the exact **section heading and quoted passage** (or file/line for doc diffs), and explicitly call out structural omissions where they belong rather than bundling everything at the bottom.

---

## 7. Phase 5: Blind Evaluation, Three-Bucket Rubric & Iteration (`v1 → v3`)

Follow the full rubric and scoring formulas in [references/evaluation-rubric-and-judge-protocol.md](references/evaluation-rubric-and-judge-protocol.md):

1. **Isolated Fast-Tier Blind Evaluation**:
   - Spawn parallel **Fast-Tier** blind reviewer agents on `dev_eval` (`splits/blind_prompts/<id>.md`).
   - **Strict Sandbox**: Blind reviewers may read *only* the skill suite and their assigned `splits/blind_prompts/<id>.md` file. They are forbidden from reading `raw/`, `curated/`, `splits/*.jsonl`, or querying live review/doc tools.
2. **Frontier-Tier Judging with the Asymmetric Three-Bucket Protocol**:
   - Historical code and document reviews are both **observational ground truth** (humans often stop early or skip secondary sections/files, whereas LLMs often emit pedantic noise or subjective copyedits). The Frontier Judge grades asymmetrically:
     - **Primary Metric — Substantive Recall**: Each atomic substantive ground-truth concern is scored `1.0` (Full Hit), `0.5` (Partial Hit), or `0.0` (Miss). Purely social remarks, scheduling/logistics comments, or multi-turn replies to post-snapshot author proposals are excluded from the denominator; multi-point doc comments are decomposed into atomic concerns.
     - **Secondary Metric — Voice & Framing (`1–5`)**: Graded across Socratic pragmatism, causal rationale (*"explain the why"*), concrete alternatives/questions, and temporal/ecosystem/stage calibration.
     - **Unmatched Extra Findings — The Three-Bucket Protocol**:
       - **Bucket A (`VALID_BONUS`, `0.0` penalty)**: Genuine bug, edge case, design flaw, unstated assumption, or contradiction aligned with the subject's philosophy that the human didn't mention in their historical pass.
       - **Bucket B (`NOISE_PENALTY`, `-0.25` penalty per item)**: Pedantic, factually wrong, anachronistic, cross-ecosystem rule leakage, stage-mismatched demand, boilerplate template nagging, subjective prose copyediting, or bikeshedding that violates the subject's guardrails.
       - **Bucket C (`AMBIGUOUS_QUEUE`, `0.0` pending)**: Plausible finding where the Judge is uncertain if the subject would endorse it. Logged to `ambiguous_for_user.md` and handled per the Phase 0 blocking/autonomy contract.
3. **Iterative Refinement Loop (`dev_eval`: `v1 → v2 → v3`)**:
   - Diagnose every `0.0` Miss and `0.5` Partial Hit on `dev_eval`, abstract the underlying principle (never hardcode `dev_eval` file names, doc titles, or IDs into the skill), tighten anti-bikeshedding/anti-copyediting guardrails for any `NOISE_PENALTY`, and re-run blind evaluation on `dev_eval` until Any-Hit Recall reaches `>= 90–95%` with `0.0%` noise.
   - In **`both` mode**, always report `code`, `doc`, and `overall` metrics side by side so strong recall on one modality never masks regressions in the other.
4. **Final Held-Out Benchmark (`blind_test_eval`: Fast Tier + Frontier Tier)**:
   - Once the skill freezes on `dev_eval`, run the untouched `blind_test_eval` split once with **Tier 1 (Fast Worker Tier)** and once with **Tier 2 (Frontier Tier)** to report both fast-model production recall and frontier-model ceiling recall (broken down by `code` vs. `doc` in `both` mode).

---

## 8. Phase 6: Live Field-Test Postmortem Calibration (`v3 → v4+`)

When the cloned skill is deployed on a live PR or document (e.g., Google Doc or RFC) and the human engineer subsequently conducts their own review on that same artifact:

1. **Diff the Bot Review Against the Human Review**:
   - **Kept Bot Comments**: Validated hits (`1.0`).
   - **Deleted / Edited Bot Comments**: Analyze *why* the human deleted or softened them; encode new negative guardrails (`NOISE_PENALTY`) or voice calibrations.
   - **Manual Comments Added by the Human**: Root-cause why the skill missed each manual comment (e.g., missing domain pattern vs. file/section self-capping vs. cross-section synthesis miss vs. bundling).
2. **Generalize & Blind-Verify**:
   - Upgrade the umbrella skill and domain sub-skills using generalizable heuristics (zero identifiers, titles, or quotes from the live artifact hardcoded in the skill).
   - Reconstruct the pre-review blind prompt packet for that live PR/document and run fresh blind evaluations on both the **Fast Tier** and **Frontier Tier** to confirm `>= 90–100%` recall on the human's manual comments and `100%` on kept bot comments with `0` false positives.

---

## References & Bundled Scripts

- **Corpus Schema, Pre-Review Snapshot Reconstruction & Hygiene**: [references/corpus-schema-and-hygiene.md](references/corpus-schema-and-hygiene.md)
- **Three-Bucket Evaluation Rubric, Judge Protocol & Live Postmortems**: [references/evaluation-rubric-and-judge-protocol.md](references/evaluation-rubric-and-judge-protocol.md)
- **Modular Domain Sub-Skill Factoring & Dual Public/Private Sync**: [references/domain-subskill-factoring.md](references/domain-subskill-factoring.md)
- **Deterministic Split & Hygiene Builder**: [scripts/build_splits.py](scripts/build_splits.py)
- **Zero-Leakage Blind Prompt Generator**: [scripts/prepare_blind_prompts.py](scripts/prepare_blind_prompts.py)
- **Pre-Review Target & Prompt Leak Validator**: [scripts/validate_corpus.py](scripts/validate_corpus.py)
- **Automated Public Tree Leak Scanner**: [scripts/verify_public_leak_free.py](scripts/verify_public_leak_free.py)
