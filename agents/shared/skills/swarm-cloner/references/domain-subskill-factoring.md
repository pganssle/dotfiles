# Factoring Cloned Personas into Domain-Specific Sub-Skills

A cloned engineering persona should **never** be shipped only as a single monolithic skill. While a full code review or design-doc review requires orchestrating multiple passes, engineers and agents frequently need targeted guidance (e.g., designing a Python data model, auditing test mocks, or stress-testing a design doc's alternatives and rollout plan) without loading unrelated rules into context.

---

## 1. The Umbrella Router + Standalone Domain Sub-Skills Pattern

Decompose the synthesized `train_reference` taxonomy into a **Top-Level Umbrella / Router Skill** plus **4–6 Standalone Domain-Specific Sub-Skills**. Always derive the exact sub-skill boundaries from the subject's empirical taxonomy rather than forcing irrelevant categories.

### A. `code` Mode Layout (`{subject}-code-review/`)

```text
skills/
├── README.md
├── skills.json                        # Auto-discovers root skills and nested domain sub-skills
├── swarm-cloner/                      # Meta-skill for cloning & evaluating engineering personas
├── {subject}-code-review/             # Umbrella & Router Skill (full multi-pass code review orchestrator)
│   ├── SKILL.md
│   ├── references/                    # Complete reference suite for single-skill fallback
│   ├── {subject}-python-typing/       # Example Sub-Skill 1: Data Modeling, Typing, Protocols & Signatures
│   ├── {subject}-api-design/          # Example Sub-Skill 2: API Surface, Modularity, Idioms & Error Semantics
│   ├── {subject}-testing-and-mocks/   # Example Sub-Skill 3: Test Doubles, Property Tests & Mutation Rigor
│   ├── {subject}-cpp-and-ml/          # Example Sub-Skill 4: Systems/C/C++ Safety & ML Runtime Invariants
│   └── {subject}-build-and-ci/        # Example Sub-Skill 5: Build Hermeticity, CI/CD, Supply Chain & VCS
└── public/                            # 100% Public-Safe OSS Editions of All Skills Above (Zero Internal Leaks)
```

### B. `doc` Mode Layout (`{subject}-doc-review/`)

For document/design-doc review personas, factor by **review dimension** (or doc domain) observed in the subject's `train_reference` comments:

```text
skills/
├── {subject}-doc-review/              # Umbrella & Router Skill (full multi-pass doc review orchestrator)
│   ├── SKILL.md                       # Core doc review philosophy, doc_type/stage calibration, section-by-section protocol, anti-copyediting filter, voice, routing table
│   ├── references/                    # Complete reference suite for single-skill fallback
│   ├── {subject}-problem-and-scope/   # Example Sub-Skill 1: Problem Framing, Motivation, Non-Goals & Hidden Assumptions
│   │   ├── SKILL.md
│   │   └── references/voice-and-examples.md
│   ├── {subject}-architecture-and-tradeoffs/ # Example Sub-Skill 2: Design Soundness, Alternatives, Invariants & Backwards Compat
│   ├── {subject}-risks-and-operations/# Example Sub-Skill 3: Failure Modes, Edge Cases, Rollout/Migration, Security & Scale
│   ├── {subject}-evidence-and-rigor/  # Example Sub-Skill 4: Claims vs. Data, Falsifiability, Cross-Section Consistency & Metrics
│   └── {subject}-clarity-and-audience/# Example Sub-Skill 5: Terminology Precision, Narrative Flow, Examples & Reader Calibration
└── public/
    └── {subject}-doc-review/          # 100% Public-Safe OSS Edition (if public docs/RFCs/PEPs are in scope)
```

*(Examples are illustrative: an ML researcher's doc-review clone might include `{subject}-experimental-methodology`, whereas a standards maintainer's might include `{subject}-spec-and-compat`.)*

### C. `both` Mode Layout (Code + Document Reviews)

Choose between two layouts in Phase 0/4 depending on how the user intends to invoke the skills:

1. **Paired Umbrellas (Recommended Default)**:
   - Ship `{subject}-code-review/` (with code sub-skills) AND `{subject}-doc-review/` (with doc sub-skills) as sibling umbrella directories.
   - Mirror the subject's core engineering philosophy and voice calibration across both umbrellas (optionally extracting a shared reference doc) so cross-cutting principles — e.g., Hyrum's Law, Socratic questioning, explicit trade-off analysis — remain consistent without loading doc-review checklists into code reviews or code-diff rules into design-doc reviews.
2. **Unified Router (`{subject}-review/`)**:
   - Ship one top-level umbrella skill (`{subject}-review/`) that inspects the artifact type (code diff, standalone document, or combined PR + design doc) and dispatches to the relevant code sub-skills, doc sub-skills, or both.
   - Best when the user routinely reviews hybrid changes (e.g., an RFC + reference implementation in the same PR) under a single trigger.

---

## 2. Design Requirements for Each Standalone Domain Sub-Skill

1. **Cardinality & Self-Containment (`> 50` Lines)**:
   - Every domain sub-skill must be a complete, standalone skill (`> 50` lines, typically `100–250` lines) with its own YAML frontmatter (`name` and `description < 1024` chars), domain philosophy, era/stage calibration, actionable review/authoring checklist, anti-bikeshedding/anti-copyediting guardrails, and `references/voice-and-examples.md`.
2. **Mutually Clear Triggering Contracts (`Use when...` / `Don't use for...`)**:
   - **Code Umbrella (`{subject}-code-review`)**: Triggers for comprehensive multi-pass code reviews of PRs, changelists, or diffs as `{subject}`; explicitly says `"Don't use for reviewing standalone design docs or Google Docs (use {subject}-doc-review)"` when paired.
   - **Doc Umbrella (`{subject}-doc-review`)**: Triggers for reviewing design docs, RFCs, PEPs, PRDs, Google Docs, or technical documentation as `{subject}`; explicitly distinguishes itself from code-diff review when paired.
   - **Domain Sub-Skills (`{subject}-<domain>`)**: Trigger both when routed from their umbrella AND when a user asks for targeted domain help (e.g., *"Audit these pytest fixtures as `{subject}`"* → `{subject}-testing-and-mocks`; *"Stress-test the rollout and failure modes in this design doc as `{subject}`"* → `{subject}-risks-and-operations`).
3. **Anti-Self-Capping & Exact Anchoring Rules in Every Sub-Skill**:
   - Include the completeness contract in both the umbrella skill and each domain sub-skill:
     - **Never self-cap findings**:
       - *Code*: Report every instance of a domain violation across all modified files, even if the file also contains a blocking logic bug.
       - *Doc*: Audit every section through the end of the document (including Alternatives, Rollout, Security, and Appendices), even if the Introduction already has a blocking problem-framing issue.
     - **Anchor at the exact offending target**:
       - *Code*: Never bundle distant lines into a single comment. Emit a separate, crisp 1–3 sentence comment at each offending constant, alias, function signature, `@property`, or branch.
       - *Doc*: Anchor each comment to its exact **section heading and quoted passage** (or file/line for doc diffs). For structural omissions (e.g., missing rollback plan), anchor to the section where that content belongs rather than dumping an unanchored wall of bullets at the end.

---

## 3. Dual Public (`public/`) vs. Private Maintenance Protocol

Whenever you create or upgrade an umbrella skill or any domain sub-skill (when dual-edition scope is active):
1. Author the full internal+public edition at `skills/{umbrella-dir}/{subject}-<domain>/` (and sync to `review_corpus/private/skill/{skill-name}/` and your local agent skills directory).
2. Generate the corresponding 100% public-safe OSS edition under `skills/public/{umbrella-dir}/{subject}-<domain>/` (and `review_corpus/public/skill/{skill-name}/`) by stripping all internal changelist citations, internal bug links, internal monorepo depot paths, internal Google Doc URLs, corporate hostnames, and proprietary project names.
   - Note: In `doc` mode, if 100% of the mined document corpus is internal/confidential, either keep the skill strictly private or build the `public/` edition solely from public writings/RFCs/PEPs/doc PRs (never leak internal doc excerpts into `public/`).
3. Run `python3 swarm-cloner/scripts/verify_public_leak_free.py --public-dir {subject}-skills/public` and `--public-dir review_corpus/public` to guarantee **zero** internal leaks before committing.
