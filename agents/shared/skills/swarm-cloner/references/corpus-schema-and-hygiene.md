# Corpus Schema, Pre-Review Snapshot Reconstruction & Data Hygiene

This reference specifies the data contracts, pre-review snapshot/diff reconstruction algorithms, and automated hygiene checks required to build a zero-leakage review corpus in `code`, `doc`, or `both` modes.

---

## 1. Canonical Review Record Schema (`schema.json`)

Every normalized review record in `raw/*.jsonl`, `curated/*.jsonl`, and `splits/*.jsonl` MUST conform to this JSON schema. Both `code` and `doc` records share the same top-level envelope, discriminated by `review_type` (`"code"` or `"doc"`, defaulting to `"code"` for backwards compatibility) and `artifact_format` (`"diff"`, `"document"`, or `"diff_with_document"`).

### A. Code Review Record (`review_type: "code"`)

```json
{
  "id": "gh-dateutil-dateutil-892",
  "review_type": "code",
  "artifact_format": "diff",
  "source": "github",
  "review_date": "2019-05-14",
  "era_context": "2019 python-dateutil codebase. Dual Python 2.7 and Python 3.x compatibility required (six). Strict backwards compatibility.",
  "project": "dateutil/dateutil",
  "url": "https://github.com/dateutil/dateutil/pull/892",
  "pr_number": 892,
  "revision_id": "a1b2c3d4",
  "author": "contributor-handle",
  "title": "Add support for ISO 8601 week dates",
  "description": "Original PR description written by the author prior to review.",
  "commit_messages": [
    "Initial implementation of ISO week date parsing"
  ],
  "linked_bug_id": "#880",
  "linked_bug_context": "Issue description and pre-review design notes.",
  "diff": "--- a/dateutil/parser/isoparser.py\n+++ b/dateutil/parser/isoparser.py\n@@ ...",
  "document": "",
  "ground_truth_comments": [
    {
      "file": "dateutil/parser/isoparser.py",
      "line": 142,
      "code_context": "+    if week > 52:",
      "section": "",
      "quoted_text": "",
      "comment": "ISO years can have 53 weeks (e.g., 2015 and 2020). What happens when week == 53 on a 52-week year vs a 53-week year?",
      "thread_context": "Author replied: Good catch, added _is_long_year check.",
      "category": "subtle-edge-case",
      "severity": "blocker"
    }
  ],
  "metadata": {
    "comment_count": 1,
    "diff_lines": 84,
    "document_lines": 0,
    "document_words": 0
  }
}
```

### B. Document Review Record (`review_type: "doc"`)

A `doc` record represents either:
- A **full pre-review document snapshot** (`artifact_format: "document"`, e.g., Google Doc, Confluence page, standalone RFC/design doc) where `document` holds the pre-review Markdown/plain text and `diff` is `""`,
- A **pre-review document diff** (`artifact_format: "diff"`, e.g., a GitHub PR updating a PEP, RFC, or Markdown documentation file) where `diff` holds the unified diff, OR
- A **diff with full pre-review document context** (`artifact_format: "diff_with_document"`) when understanding section-wide structure is essential for reviewing an incremental doc change.

```json
{
  "id": "doc-rfc-0042",
  "review_type": "doc",
  "artifact_format": "document",
  "doc_type": "design-doc",
  "doc_stage": "review",
  "source": "gdocs",
  "review_date": "2025-03-18",
  "era_context": "2025 platform team design review. Existing service runs on Python 3.12 with strict backwards-compatibility requirements for external SDK callers.",
  "project": "platform/sdk",
  "url": "https://docs.example.com/document/d/example-id",
  "revision_id": "rev-47",
  "author": "author-handle",
  "title": "Design Doc: Streaming Checkpoint Serialization v2",
  "description": "Proposal to replace pickle-based checkpointing with a versioned binary envelope.",
  "commit_messages": [],
  "linked_bug_id": "#412",
  "linked_bug_context": "Motivation issue describing checkpoint compatibility failures across minor releases.",
  "diff": "",
  "document": "# Streaming Checkpoint Serialization v2\n\n## Goals\n...\n## Proposed Format\nAll checkpoints will encode timestamps as local naive ISO strings...\n",
  "ground_truth_comments": [
    {
      "file": "",
      "line": null,
      "code_context": "",
      "section": "Proposed Format",
      "quoted_text": "All checkpoints will encode timestamps as local naive ISO strings",
      "comment": "Why local naive timestamps instead of UTC with an explicit offset or Unix epoch? Across machines in different time zones or across DST transitions, naive local timestamps are ambiguous and break cross-region replay.",
      "thread_context": "Author replied: Good catch, switching to UTC RFC 3339.",
      "category": "architecture-and-tradeoffs",
      "severity": "blocker"
    }
  ],
  "metadata": {
    "comment_count": 1,
    "diff_lines": 0,
    "document_lines": 215,
    "document_words": 1840
  }
}
```

---

## 2. Pre-Review Snapshot & Diff Reconstruction (Avoiding Post-Fix Contamination)

The #1 failure mode in review dataset mining is fetching the **final merged diff** or the **current live post-review document** instead of the exact **pre-review state** that the reviewer actually inspected.

### Why Post-Review Artifacts Corrupt Blind Evaluations
1. **Erased Bugs & Design Gaps**: After the reviewer leaves a comment (*"Line 42 has an off-by-one error"* or *"Section 3 omits rollback behavior"*), the author pushes a fixup commit or edits the doc and resolves the comment. In the final merged diff or live doc, the flaw is gone and the fix is already present — a blind evaluator cannot catch a flaw that no longer exists.
2. **Direct Answer Leakage**: Authors routinely copy a reviewer's suggested phrasing, table, or helper name directly into the code or document, or add a revision-history bullet (*"Added rollback section per reviewer"*), leaking the ground-truth answer directly into the prompt.

### Reconstruction Algorithms by Platform

#### A. GitHub Pull Requests (`code` or repo-hosted `doc` diffs)
1. Fetch the PR review list (`gh api repos/{owner}/{repo}/pulls/{pr}/reviews`) and inline review comments (`gh api repos/{owner}/{repo}/pulls/{pr}/comments`).
2. Extract the `commit_id` (or `original_commit_id`) on which the target reviewer's first substantive review was submitted, along with the PR's `base.sha`.
3. Fetch the commit list (`gh api repos/{owner}/{repo}/pulls/{pr}/commits`) and identify all commits authored *on or before* the timestamp of the reviewer's initial review pass (excluding commits whose message matches post-review fixup patterns).
4. Reconstruct the exact pre-review diff using the GitHub compare API:
   ```bash
   gh api repos/{owner}/{repo}/compare/{base_sha}...{pre_review_commit_sha} \
     -H "Accept: application/vnd.github.v3.diff"
   ```
5. **Fallback when `original_commit_id` was force-pushed/GC'd**:
   - Inspect each inline comment's `diff_hunk` stored permanently in the GitHub PR comments API.
   - Verify whether the target lines in `diff_hunk` exist in the current PR diff. If a post-review commit modified those lines, diff the parent commit prior to the `"Address review comments"` commit or reconstruct the pre-review hunk directly from `diff_hunk`.

#### B. Snapshot-Based Code Review Systems (e.g., Gerrit Patchsets / Corporate Changelists)
1. Inspect the review comment metadata to identify the exact **patchset / snapshot number** (`snapshot_index`) on which the reviewer anchored their comments.
2. Fetch the unified diff at `--snapshot={snapshot_index}` (comparing base `0` against `snapshot_index`), never the final submitted snapshot.

#### C. Collaborative Documents (e.g., Google Docs, Confluence, Notion)
1. **Fetch All Comments — Including Resolved Comments**: Most historical doc reviews have resolved comments; never filter to open comments only. Extract each reviewer comment's timestamp, `quoted_text` (`quotedFileContent` / anchor text), nearest section heading, and thread context.
2. **Determine the Pre-Review Cutoff Timestamp (`first_review_ts`)**: Find the earliest timestamp of the target reviewer's first substantive review pass on the document.
3. **Export the Pre-Review Revision**:
   - Query the document's revision history and select the latest revision with `modifiedTime <= first_review_ts`. Record its `revision_id` in the schema.
   - Export that revision as Markdown or clean plain text with **all comments and suggested edits stripped** (never export with comments rendered inline or in footnotes).
4. **Verify Anchor Integrity (Handling Pruned / Coalesced Revisions)**:
   - Collaborative editors periodically coalesce old revisions. After exporting the candidate revision, verify that each substantive ground-truth comment's `quoted_text` exists verbatim (up to whitespace/light Markdown normalization) in `record["document"]`.
   - If revision history is unavailable or pruned such that the author's post-review edits overwrote the anchored passages:
     - **Never put a post-fix contaminated document into `dev_eval` or `blind_test_eval`!**
     - Either drop the record, or (only if the comment + `quoted_text` remain completely self-contained) keep it strictly in `train_reference` with an explicit provenance note.
5. **Forum / Mailing-List RFC Reviews (e.g., Discourse, `python-dev`, PEP threads)**:
   - Capture the exact draft text or PEP revision published *before* the reviewer's reply timestamp, and anchor each ground-truth comment to the quoted passage (`> ...`) the reviewer responded to.

---

## 3. Automated Hygiene Filters (`build_splits.py` & `validate_corpus.py`)

Every mined record must pass five automated hygiene filters before entering `splits/`:

1. **Target Existence Check (`verify_comment_in_diff` / `verify_comment_in_document`)**:
   - For diff-based records (`code` or doc diffs), `validate_corpus.py` extracts each ground-truth comment's `code_context` / `diff_hunk` target lines and verifies they exist in `record["diff"]`.
   - For document-snapshot records (`doc`), `validate_corpus.py` normalizes whitespace and light inline Markdown styling (`*`, `_`, `` ` ``) and verifies that each ground-truth comment's `quoted_text` (or `code_context`) exists in `record["document"]`. Any mismatch flags possible post-fix document contamination.
2. **Post-Review Fixup Commit & Doc-Changelog Stripping (`is_post_review_commit` / `sanitize_document_text`)**:
   - Commit messages matching post-review fixup regexes (`"address review comments"`, `"fix per <reviewer>"`) are stripped by `build_splits.py` and rejected by `validate_corpus.py`.
   - Document metadata headers listing the reviewer (`Reviewers:`, `Approvers:`, `LGTM:`, `Reviewed by:`) and revision-history/changelog lines referencing post-review feedback or reviewer aliases are stripped before prompt generation and checked by `validate_corpus.py`.
3. **Author Resolution Reply Stripping (`is_author_resolution_reply`)**:
   - When mining comment threads, extract only comments authored by the target reviewer and strip any accidentally captured author resolution replies (`"Done."`, `"Fixed."`, `"Moved to..."`, `"Updated."`, `"Marked as resolved"`).
4. **Administrative / Social / Logistics Comment Exclusion (`has_substantive_comments`)**:
   - Records whose only comments from the reviewer are purely administrative, social, or scheduling/logistics remarks (`"LGTM"`, `"SGTM"`, `"+1"`, `"Looks good to me"`, `"Replaced by #123"`, `"Let's discuss in tomorrow's sync"`) contain zero substantive review signal and are automatically excluded from `dev_eval` and `blind_test_eval`.
5. **Reviewer Identity & Alias Sanitization**:
   - Both the reviewer's username/handle (`--reviewer-handle`) AND display-name aliases (`--reviewer-alias`, e.g., `"Paul Ganssle"`) are sanitized from descriptions, linked-issue context, and doc metadata headers so blind prompts never leak who reviewed the artifact.

---

## 4. Temporal, Ecosystem & Document-Stage Context (`era_context`, `doc_type`, `doc_stage`)

Review standards evolve over time and vary across artifact maturity:
- Every record MUST carry `review_date` (`YYYY-MM-DD`) and a descriptive `era_context` string (language/toolchain versions, system constraints, and repo/team conventions at that date).
- Every `doc` record SHOULD also carry:
  - `doc_type`: e.g. `design-doc`, `rfc`, `pep`, `prd`, `architecture-spec`, `user-docs`, `postmortem`.
  - `doc_stage`: e.g. `early-draft` (problem/direction exploration), `review` (standard design/RFC review), `final` (approval/sign-off).
- `prepare_blind_prompts.py` places `review_date`, `era_context`, `doc_type`, and `doc_stage` at the very top of every blind prompt packet so the blind reviewer calibrates its feedback without anachronisms or stage-mismatched demands.
