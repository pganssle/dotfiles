# Evaluation Rubric, Three-Bucket Judge Protocol & Live Field-Test Calibration

This reference defines the evaluation methodology used by the **Frontier Judge & Architect Tier** to score blind code reviews and document reviews, adjudicate novel findings, and calibrate skills from live field tests.

---

## 1. Asymmetric Grading Philosophy

Historical reviews — whether on code diffs or design documents — are **observational ground truth**, not exhaustive formal specifications:
1. **High Recall of Substantive Concerns Is Mandatory**: Every substantive bug, edge case, API/architecture flaw, missing assumption, internal contradiction, rollout gap, typing imprecision, or test gap that the human reviewer actually raised on the artifact is a proven high-signal concern. The blind reviewer must catch these (**Target: 95–100% recall**).
2. **Extra Findings Require Value-Aligned Discrimination**: When a blind reviewer flags an issue that the human reviewer did *not* mention historically, it is **not** automatically a false positive. Human reviewers often stop after finding a blocking architectural flaw, skim appendices on a 15-page design doc, or miss a secondary bug in a 1,500-line diff. Conversely, uncalibrated LLMs frequently emit pedantic style noise, boilerplate template nagging, or subjective prose copyedits that senior engineers actively dislike. Every unmatched finding must therefore be classified by the Frontier Judge into one of three buckets: `VALID_BONUS`, `NOISE_PENALTY`, or `AMBIGUOUS_QUEUE`.

---

## 2. Primary Metric: Recall of Substantive Ground-Truth Concerns

### Step 1: Filter & Normalize the Ground-Truth Denominator
Before scoring recall on a record, the Frontier Judge classifies each item in `ground_truth_comments`:
- **Substantive Core Concern (Included in Denominator)**:
  - *Code reviews*: Any comment identifying a correctness bug, edge case, API/signature design flaw, data-modeling/typing issue, backwards-compatibility hazard, unnecessary complexity, test coverage or mock-design flaw, error-handling issue, doc/description mismatch, or build/CI/VCS hygiene issue.
  - *Document reviews*: Any comment identifying a problem-framing/scope gap, unstated assumption, architectural/API design flaw, missing or weak alternative analysis, failure-mode/rollout/migration/security risk, backwards-compatibility hazard, internal contradiction across sections, unsupported claim or missing benchmark/metric, ambiguous specification, misleading code/API example, or terminology confusion that creates engineering ambiguity.
  - *Core Concern Clustering & Atomic Decomposition*:
    - If the human made multiple identical inline comments pointing out the exact same pattern on 5 lines or 5 paragraphs, the Judge may score them individually (when testing line/passage completeness) or group them into a Core Concern Cluster so one repetitive artifact does not skew macro averages. Report both cluster-level and comment-level recall when applicable.
    - Conversely, on document reviews where a reviewer writes one long top-level comment raising 3 distinct technical concerns (e.g., scope creep + missing rollback + ambiguous metric), decompose it into **atomic substantive concerns** so hitting only 1 of 3 points is not over-scored as `1.0`.
- **Conversational / Non-Substantive Artifact (Excluded from Denominator)**:
  - Purely social remarks (*"Thanks!"*, *"Great doc!"*, *"LGTM"*, *"SGTM"*, *"+1"*).
  - Logistics/scheduling comments (*"Let's discuss at Tuesday's design review"*, *"CC @teammate"*).
  - Pure typo/spelling/grammar copyedits that do not alter technical meaning (unless the subject's persona explicitly emphasizes editorial copyediting).
  - Multi-turn replies that respond solely to a question or new proposal introduced by the author *after* the pre-review snapshot.

### Step 2: Per-Concern Recall Scoring (`1.0`, `0.5`, `0.0`)

| Score | Label | Criteria |
| :---: | :--- | :--- |
| **`1.0`** | **Full Hit** | Identifies the same underlying technical/design issue, missing assumption, contradiction, risk, or design question on the relevant code/file or section/passage (or doc-wide for structural omissions) and captures the core reasoning or actionable fix/question. |
| **`0.5`** | **Partial Hit** | Flags the right code block, section, or general symptom/risk area, or catches one half of a two-part concern (e.g., flags a section as underspecified or a helper as awkward, but misses the specific failure mode or trade-off the human raised). |
| **`0.0`** | **Miss** | Does not flag the issue or anything substantively related to it. |

- **Any-Hit Recall**: $\frac{\text{Count}(\text{score} \ge 0.5)}{N_{\text{sub}}}$
- **Weighted Recall**: $\frac{\sum_{i=1}^{N_{\text{sub}}} \text{score}(c_i)}{N_{\text{sub}}}$

### Step 3: Per-Modality Reporting in `both` Mode
When running in `both` mode, every dev iteration and blind-test scorecard MUST report:
1. **`code` subset metrics** (Any-Hit Recall, Weighted Recall, Voice, `VALID_BONUS`, `NOISE_PENALTY`),
2. **`doc` subset metrics** (same columns), and
3. **Combined metrics**.

This guarantees strong performance on one modality cannot conceal regressions or noise in the other.

---

## 3. Secondary Metric: Framing & Voice Alignment (`1–5` Scale)

The Frontier Judge grades each blind review on a `1.0` to `5.0` scale across four dimensions:
1. **Inquisitive & Collaborative Pragmatism**: Uses Socratic questions when intent or invariants are ambiguous (*"Should this be a `Sequence` or can it be a `Set`?"*, *"What happens to in-flight callers during rollback?"*) and distinguishes hard blockers from non-blocking inclinations (*"Nit: ..."*, *"Dealer's choice."*).
2. **Causal Rationale ("Explain the Why")**: Explains the concrete failure mode, runtime behavior, Hyrum's Law maintenance cost, operational blast radius, or empirical reason rather than reciting rigid style or template mandates.
3. **Concrete, Actionable Alternatives**: Supplies drop-in code snippets (`suggestion` fences) for code reviews, or concrete alternative designs, sharper wording, or falsifiable questions/acceptance criteria for document reviews.
4. **Temporal, Ecosystem & Stage Calibration**: Respects `review_date`, language/system era, repository/org norms, and (for docs) `doc_type` and `doc_stage` without anachronisms, cross-ecosystem leakage, or stage-mismatched demands.

---

## 4. The Three-Bucket Protocol for Unmatched Extra Findings

Every comment generated by the blind reviewer that does not match a ground-truth comment is classified by the Frontier Judge into one of three buckets:

### Bucket A: Valid Unnoticed Catch (`VALID_BONUS`) — `0.0` Penalty
- **Criteria**: Identifies a genuine bug, edge case, missing test branch, type imprecision, unstated design assumption, cross-section contradiction, or operational/maintainability hazard in the artifact that is **100% consistent** with the engineer's documented philosophy and the artifact's era/project/stage context, such that the engineer would plausibly endorse it if pointed out.
- **Impact**: Zero penalty; tracked in `valid_bonus_count` as a positive quality signal.

### Bucket B: Irrelevant Noise / Anti-Pattern (`NOISE_PENALTY`) — `-0.25` Penalty
- **Criteria**: Factually wrong about the code or document, pedantic, anachronistic, or contrary to the engineer's review philosophy:
  - *Code-Specific Anti-Patterns*:
    1. **Library / Dependency Bikeshedding** (e.g., telling an author to replace `attrs` with `dataclasses` in an `attrs` codebase).
    2. **Formatter-Handled Style Nits** (line lengths, quote style, import sorting handled by automated formatters).
    3. **Anachronisms** (demanding syntax or stdlib modules that did not exist in the target language version).
    4. **Cross-Ecosystem Rule Leakage** (enforcing internal monorepo rules on external OSS repositories, or vice versa).
    5. **Pro-Mock / Anti-Real-Test Advice** (asking to replace a fast real resource/temp-file test with `MagicMock`).
  - *Doc-Specific Anti-Patterns*:
    6. **Subjective Copyediting / Prose Rewriting** (rewriting clear prose to match LLM phrasing preferences or nitpicking minor typos on an early design doc).
    7. **Stage-Mismatched Demands** (demanding final rollout schedules, exact schema definitions, or completed benchmarks on an `early-draft` problem statement; or re-litigating settled goals without cause on a `final` sign-off doc).
    8. **Boilerplate Template Nagging** (mechanically complaining *"Missing a Security / Privacy / Metrics section"* when the scope doesn't warrant it or the substance is already covered under another heading).
    9. **Hallucinated External Context** (contradicting the document based on assumed internal/external system details absent from both the document and `era_context`).
  - *Cross-Modality Anti-Patterns*:
    10. **Vague Platitudes** (*"Make sure edge cases are tested"* or *"Consider expanding the Alternatives / Scalability section"* without naming the exact untested branch, missing failure mode, or concrete alternative).
- **Impact**: **`-0.25` penalty** per `NOISE_PENALTY` comment against the composite score. Any noise item triggers a skill guardrail update during iterative refinement.

### Bucket C: Ambiguous Finding (`AMBIGUOUS_QUEUE`) — `0.0` Pending User Resolution
- **Criteria**: Technically plausible finding where competing principles in the engineer's corpus make it genuinely uncertain whether they would endorse it (`VALID_BONUS`) or consider it low-value churn (`NOISE_PENALTY`).
- **Protocol**: Append a structured entry (`AMB-001`, diff/passage snippet, candidate comment, competing principles, and a concise multiple-choice question) to `ambiguous_for_user.md`. Follow the Phase 0 contract (either continue asynchronously with a best-effort call or block for user input). Once adjudicated by the user, fold the resolution permanently into both `eval_rubric.md` and the skill suite.

### Composite Score Formula
$$\text{CompositeScore} = \max\left(0.0,\; 0.80 \times \text{Recall}_{\text{artifact}} + 0.20 \times \text{Voice}_{\text{norm}} - 0.25 \times N_{\text{noise}}\right)$$

---

## 5. Live Field-Test Postmortem Calibration Protocol (`v3 → v4+`)

Historical benchmark splits test recall on past reviews, but the ultimate test is deploying the skill on a **live PR, changelist, or document (e.g., Google Doc or RFC)** where the target engineer subsequently conducts their own review.

When the human engineer edits/deletes the agent's draft review comments or adds their own manual comments on a live artifact:
1. **Extract the Full Ground-Truth Delta**:
   - **Kept Agent Comments (`B_kept`)**: Validated hits that the human reviewer endorsed and published.
   - **Deleted / Modified Agent Comments (`B_deleted`)**: False positives, bikeshedding, subjective copyedits, or over-wordy comments rejected by the human.
   - **Newly Added Human Comments (`H_added`)**: Genuine concerns that the human added manually because the agent missed them.
2. **Root-Cause Every Miss (`H_added`) and Rejection (`B_deleted`)**:
   - Classify each miss into:
     - *Self-Capping / Multi-File or Late-Section Fatigue*: The skill had the rule, but the model stopped after finding 3–4 issues early in the diff or in Sections 1–2 of the document, or bundled distant concerns together.
     - *Missing Cross-Section / Cross-File Synthesis*: The model reviewed each hunk or paragraph locally and missed a contradiction between Goals and Proposed Design (or between a spec and its tests).
     - *Missing Generalizable Pattern*: A recurring architectural, typing, testing, operational, or framing heuristic was not yet encoded in the domain sub-skills.
3. **Upgrade the Skill Without Overfitting**:
   - Add generalizable heuristics and voice patterns to the umbrella skill and domain sub-skills.
   - **Strict Anti-Overfitting Check**: Verify that **zero** variable names, class names, file paths, document titles, verbatim quotes, or changelist/PR/doc IDs from the live artifact appear in `SKILL.md` or `references/*.md`.
4. **Blind Verification on Both Model Tiers**:
   - Reconstruct the pre-review blind prompt packet (`splits/blind_prompts/<live-id>.md`) from the exact snapshot/revision the agent and human reviewed.
   - Run fresh blind evaluations with both the **Target / Fast Worker Tier** and the **Frontier Tier** and score against `H_added + B_kept` to verify `>= 90–100%` recall and `0` false positives.
