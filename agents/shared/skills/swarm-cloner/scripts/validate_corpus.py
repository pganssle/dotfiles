#!/usr/bin/env python3
"""Validates JSONL corpus files and blind evaluation prompts for code and/or doc reviews.

Checks:
1. Schema conformity: required fields, non-null, field types, date regex, and
   `review_type` / `--mode` consistency.
2. Pre-review anchor existence:
   - Code & doc-diff records: verifies each ground-truth inline comment's
     `code_context` / `diff_hunk` target line exists in `record['diff']`.
   - Document-snapshot records: verifies each ground-truth comment's
     `quoted_text` (or `code_context`) exists in `record['document']` after
     whitespace and light Markdown normalization (flagging post-fix doc edits).
3. Pre-review commit & document changelog hygiene: ensures `commit_messages` and
   document headers/changelogs do not leak post-review fixups or reviewer identity.
4. Zero-leakage verification on blind prompt packets (`# Code Review Request:`
   and `# Document Review Request:`).
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import enum
import json
import logging
from pathlib import Path
import re
import sys
from typing import Any

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger("validate_corpus")


class ReviewMode(enum.StrEnum):
    CODE = "code"
    DOC = "doc"
    BOTH = "both"


class ReviewType(enum.StrEnum):
    CODE = "code"
    DOC = "doc"


DOC_BEGIN_MARKER = "<!-- BEGIN DOCUMENT UNDER REVIEW -->"
DOC_END_MARKER = "<!-- END DOCUMENT UNDER REVIEW -->"

REQUIRED_FIELDS: tuple[str, ...] = (
    "id",
    "source",
    "review_date",
    "era_context",
    "project",
    "title",
    "description",
    "ground_truth_comments",
)

DATE_REGEX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NUMBERED_DIFF_LINE_RE = re.compile(r"^\s*\d*\s*(?:\|\s*\d*\s*)?\|[ +-]?(.*)$")
DOC_HEADER_REVIEWER_LINE_RE = re.compile(
    r"^\s*(?:\|\s*)?(?:[*_]{0,2})(?:Reviewers?|Approvers?|LGTM|Reviewed\s+by|Sign-?off)(?:[*_]{0,2})\s*(?::|\|)",
    re.I,
)


def build_post_review_commit_patterns(
    reviewer_handle: str,
    reviewer_aliases: Sequence[str] = (),
) -> tuple[re.Pattern[str], ...]:
    identifiers = [ident.strip() for ident in (reviewer_handle, *reviewer_aliases) if ident and ident.strip()]
    patterns: list[re.Pattern[str]] = [
        re.compile(
            r"\b(?:address|addressing|fix|fixes|fixed|incorporat\w*|apply|applied)\s+(?:(?:pr|doc|all|the|some|further|code)\s+)*(?:review|comments?|feedback)\b",
            re.I,
        ),
        re.compile(r"\b(?:per|after)\s+(?:review|feedback|comments?)\b", re.I),
        re.compile(r"\b(?:review\s+feedback|review\s+comments?)\b", re.I),
        re.compile(r"\baddressed\s+comments\b", re.I),
        re.compile(r"\bchanges\s+from\s+review\b", re.I),
        re.compile(r"\brespond(?:ed)?\s+to\s+review\b", re.I),
    ]
    for ident in identifiers:
        escaped = re.escape(ident)
        patterns.append(re.compile(rf"\b(?:fix|fixed|fixes|per|addressed|updated)\s+per\s+(?:{escaped}|reviewer)\b", re.I))
        patterns.append(re.compile(rf"\b{escaped}\b", re.I))
    return tuple(patterns)


def is_post_review_commit(msg: str, patterns: Sequence[re.Pattern[str]]) -> bool:
    msg_str = str(msg).strip()
    return any(p.search(msg_str) for p in patterns)


def extract_target_lines(code_context: str) -> list[str]:
    """Extracts candidate target code lines from code_context or diff_hunk."""
    if not code_context:
        return []
    lines = [l.strip() for l in code_context.strip().splitlines() if l.strip()]
    if not lines:
        return []

    if any(l.startswith(("@@", "+++", "---")) for l in lines) or all(l[0] in "+- " for l in lines if l):
        candidates: list[str] = []
        for l in reversed(lines):
            if l.startswith("@@"):
                continue
            clean = l[1:].strip() if l[0] in "+- " else l.strip()
            if len(clean) >= 4 and clean not in ("pass", "return", "{", "}", "None"):
                candidates.append(clean)
                break
        for l in lines:
            if l.startswith("+"):
                clean = l[1:].strip()
                if len(clean) >= 4 and clean not in candidates:
                    candidates.append(clean)
        return candidates

    return [l.strip() for l in lines if len(l.strip()) >= 4]


def normalize_diff_lines(diff_text: str) -> list[str]:
    """Normalizes lines in diff text by stripping diff prefixes and line numbers."""
    norm: list[str] = []
    for l in diff_text.splitlines():
        m = NUMBERED_DIFF_LINE_RE.match(l)
        if m:
            c = m.group(1).strip()
            if c:
                norm.append(c)
        elif l.startswith(("+", "-", " ")):
            c = l[1:].strip()
            if c:
                norm.append(c)
        else:
            c = l.strip()
            if c:
                norm.append(c)
    return norm


def normalize_prose_text(text: str) -> str:
    """Normalizes document prose for resilient pre-review quote matching."""
    cleaned_lines = [re.sub(r"^\s*(?:>+\s*|[-*+]\s+)", "", line) for line in text.splitlines()]
    joined = " ".join(cleaned_lines)
    joined = re.sub(r"[*_`]+", "", joined)
    joined = re.sub(r"\s+", " ", joined).strip()
    return joined


def verify_comment_in_diff(
    cmt: Mapping[str, Any],
    diff_text: str,
    norm_lines: Sequence[str],
) -> tuple[bool, str]:
    """Verifies that the target line of a ground-truth comment exists in record['diff']."""
    ctx = cmt.get("code_context")
    if not ctx:
        return True, ""

    targets = extract_target_lines(str(ctx))
    if not targets:
        return True, ""

    for target in targets:
        if target in diff_text:
            return True, ""
        for dl in norm_lines:
            if target in dl or (len(dl) >= 10 and dl in target):
                return True, ""

    return False, targets[0]


def verify_comment_in_document(
    quote: str,
    document_text: str,
    normalized_document: str,
) -> tuple[bool, str]:
    """Verifies that a ground-truth comment's quoted passage exists in record['document']."""
    if not quote or not quote.strip():
        return True, ""

    norm_quote = normalize_prose_text(quote)
    if len(norm_quote) < 4:
        return True, ""

    if quote.strip() in document_text or norm_quote.lower() in normalized_document.lower():
        return True, ""

    # Fallback: check whether any substantive individual line from a multi-line quote matches.
    quote_lines = [normalize_prose_text(line) for line in quote.splitlines()]
    substantive_lines = [line for line in quote_lines if len(line) >= 12]
    if substantive_lines and all(line.lower() in normalized_document.lower() for line in substantive_lines):
        return True, ""

    return False, norm_quote[:120]


def infer_record_review_type(record: Mapping[str, Any]) -> ReviewType | None:
    raw_type = record.get("review_type")
    if raw_type is not None and str(raw_type).strip():
        normalized = str(raw_type).strip().lower()
        if normalized == ReviewType.CODE:
            return ReviewType.CODE
        if normalized == ReviewType.DOC:
            return ReviewType.DOC
        return None
    if str(record.get("document", "")).strip() and not str(record.get("diff", "")).strip():
        return ReviewType.DOC
    return ReviewType.CODE


def find_document_leak_errors(
    document_text: str,
    prefix: str,
    reviewer_handle: str,
    reviewer_aliases: Sequence[str],
    commit_patterns: Sequence[re.Pattern[str]],
) -> list[str]:
    """Flags reviewer-identifying metadata headers or post-review changelog entries in a document."""
    errors: list[str] = []
    identifiers = [ident.strip() for ident in (reviewer_handle, *reviewer_aliases) if ident and ident.strip()]
    in_changelog_section = False

    for line_idx, line in enumerate(document_text.splitlines(), start=1):
        stripped = line.strip()
        if re.match(r"^#{1,6}\s+", stripped):
            in_changelog_section = bool(
                re.search(r"\b(?:revision\s+history|changelog|change\s+log|document\s+history)\b", stripped, re.I)
            )
        if DOC_HEADER_REVIEWER_LINE_RE.match(line) and any(
            re.search(rf"\b{re.escape(ident)}\b", line, flags=re.IGNORECASE) for ident in identifiers
        ):
            errors.append(f"{prefix}:document:{line_idx}: Reviewer-identifying metadata header leaked: '{stripped}'")
        elif in_changelog_section and any(p.search(stripped) for p in commit_patterns):
            errors.append(f"{prefix}:document:{line_idx}: Post-review changelog entry leaked: '{stripped}'")
    return errors


def validate_record(
    record: Any,
    line_num: int,
    filename: str,
    commit_patterns: Sequence[re.Pattern[str]],
    check_targets: bool = True,
    check_commits: bool = True,
    mode: ReviewMode = ReviewMode.BOTH,
    reviewer_handle: str = "pganssle",
    reviewer_aliases: Sequence[str] = (),
) -> list[str]:
    errors: list[str] = []
    prefix = f"{filename}:{line_num}"

    if not isinstance(record, Mapping):
        return [f"{prefix}: line must be a JSON object"]

    for rf in REQUIRED_FIELDS:
        if rf not in record:
            errors.append(f"{prefix}: missing required field '{rf}'")
        elif record[rf] is None:
            errors.append(f"{prefix}: required field '{rf}' cannot be null")

    review_type = infer_record_review_type(record)
    if review_type is None:
        errors.append(f"{prefix}: 'review_type' must be 'code' or 'doc', got '{record.get('review_type')}'")
        return errors

    if mode != ReviewMode.BOTH and review_type != mode:
        errors.append(f"{prefix}: record review_type '{review_type}' does not match --mode '{mode}'")

    if "review_date" in record and isinstance(record["review_date"], str):
        if not DATE_REGEX.match(record["review_date"]):
            errors.append(f"{prefix}: 'review_date' must match YYYY-MM-DD: '{record['review_date']}'")

    raw_diff = record.get("diff", "")
    raw_document = record.get("document", "")
    diff_text = raw_diff if isinstance(raw_diff, str) else ""
    document_text = raw_document if isinstance(raw_document, str) else ""

    if review_type == ReviewType.CODE:
        if not diff_text.strip():
            errors.append(f"{prefix}: code record 'diff' must be a non-empty string")
    else:
        if not diff_text.strip() and not document_text.strip():
            errors.append(f"{prefix}: doc record must have a non-empty 'document' and/or 'diff'")

    norm_diff_lines = normalize_diff_lines(diff_text) if diff_text.strip() else []
    norm_doc_text = normalize_prose_text(document_text) if document_text.strip() else ""

    if "ground_truth_comments" in record:
        cmts = record["ground_truth_comments"]
        if not isinstance(cmts, list) or not cmts:
            errors.append(f"{prefix}: 'ground_truth_comments' must be a non-empty list")
        else:
            for idx, cmt in enumerate(cmts):
                if not isinstance(cmt, Mapping) or not str(cmt.get("comment", "")).strip():
                    errors.append(f"{prefix}:comments[{idx}]: 'comment' must be a non-empty string")
                    continue
                if not check_targets:
                    continue

                if cmt.get("code_context") and diff_text.strip():
                    ok, target_line = verify_comment_in_diff(cmt, diff_text, norm_diff_lines)
                    if not ok:
                        errors.append(
                            f"{prefix}:comments[{idx}]: Target line '{target_line}' "
                            f"not found in record['diff'] (possible post-fix diff contamination)"
                        )
                elif cmt.get("code_context") and document_text.strip() and review_type == ReviewType.DOC:
                    ok, target_quote = verify_comment_in_document(str(cmt["code_context"]), document_text, norm_doc_text)
                    if not ok:
                        errors.append(
                            f"{prefix}:comments[{idx}]: Target passage '{target_quote}' "
                            f"not found in record['document'] (possible post-fix document contamination)"
                        )

                if cmt.get("quoted_text") and document_text.strip():
                    ok, target_quote = verify_comment_in_document(str(cmt["quoted_text"]), document_text, norm_doc_text)
                    if not ok:
                        errors.append(
                            f"{prefix}:comments[{idx}]: Target quoted_text '{target_quote}' "
                            f"not found in record['document'] (possible post-fix document contamination)"
                        )

    if check_commits and "commit_messages" in record:
        c_msgs = record["commit_messages"]
        if isinstance(c_msgs, str):
            c_msgs = [c_msgs]
        elif not isinstance(c_msgs, list):
            c_msgs = []
        for cidx, cmsg in enumerate(c_msgs):
            if is_post_review_commit(str(cmsg), commit_patterns):
                errors.append(f"{prefix}:commit_messages[{cidx}]: Post-review fixup commit leakage: '{cmsg}'")

    if check_commits and document_text.strip():
        errors.extend(
            find_document_leak_errors(document_text, prefix, reviewer_handle, reviewer_aliases, commit_patterns)
        )

    return errors


def _check_text_for_reviewer_leak(
    text: str,
    reviewer_handle: str,
    reviewer_aliases: Sequence[str],
) -> list[str]:
    leaked: list[str] = []
    identifiers = [ident.strip() for ident in (reviewer_handle, *reviewer_aliases) if ident and ident.strip()]
    for ident in identifiers:
        escaped = re.escape(ident)
        cleaned = re.sub(rf"\b{escaped}/[\w\-]+", "repo", text, flags=re.IGNORECASE)
        cleaned = re.sub(rf"https?://[^\s]*{escaped}[^\s]*", "url", cleaned, flags=re.IGNORECASE)
        if re.search(rf"\b{escaped}\b", cleaned, re.IGNORECASE):
            leaked.append(ident)
    return leaked


def validate_blind_prompt(
    filepath: Path,
    reviewer_handle: str,
    commit_patterns: Sequence[re.Pattern[str]],
    mode: ReviewMode = ReviewMode.BOTH,
    reviewer_aliases: Sequence[str] = (),
) -> list[str]:
    """Validates a markdown blind prompt packet for structural completeness and zero leakage."""
    if not filepath.exists():
        return [f"Prompt file not found: {filepath}"]

    content = filepath.read_text(encoding="utf-8")
    errors: list[str] = []

    if content.startswith("# Code Review Request:"):
        prompt_type = ReviewType.CODE
    elif content.startswith("# Document Review Request:"):
        prompt_type = ReviewType.DOC
    else:
        return [f"{filepath.name}: Missing '# Code Review Request:' or '# Document Review Request:' header"]

    if mode != ReviewMode.BOTH and prompt_type != mode:
        errors.append(f"{filepath.name}: Prompt type '{prompt_type}' does not match --mode '{mode}'")

    if prompt_type == ReviewType.CODE:
        if "## Code Diff Under Review" not in content:
            errors.append(f"{filepath.name}: Missing '## Code Diff Under Review' section")
        diff_match = re.search(r"```diff\s*\n(.*?)\n```", content, re.DOTALL)
        if not diff_match or not diff_match.group(1).strip():
            errors.append(f"{filepath.name}: Missing or empty diff in ```diff code block")
    else:
        has_doc_section = "## Document Under Review" in content or "## Full Pre-Review Document Context" in content
        has_diff_section = "## Document Diff Under Review" in content
        if not (has_doc_section or has_diff_section):
            errors.append(
                f"{filepath.name}: Missing '## Document Under Review' or '## Document Diff Under Review' section"
            )
        if has_doc_section:
            doc_match = re.search(
                rf"{re.escape(DOC_BEGIN_MARKER)}\s*\n(.*?)\n{re.escape(DOC_END_MARKER)}",
                content,
                re.DOTALL,
            )
            if not doc_match or not doc_match.group(1).strip():
                errors.append(f"{filepath.name}: Missing or empty document body between document markers")
            else:
                errors.extend(
                    find_document_leak_errors(
                        doc_match.group(1),
                        filepath.name,
                        reviewer_handle,
                        reviewer_aliases,
                        commit_patterns,
                    )
                )
        if has_diff_section:
            diff_match = re.search(r"```diff\s*\n(.*?)\n```", content, re.DOTALL)
            if not diff_match or not diff_match.group(1).strip():
                errors.append(f"{filepath.name}: Missing or empty diff in ```diff code block")

    commit_match = re.search(r"## Commit Messages\s*\n(.*?)(?:\n##|\n---)", content, re.DOTALL)
    if commit_match:
        for line in commit_match.group(1).splitlines():
            line_clean = line.strip().lstrip("-*").strip()
            if line_clean and is_post_review_commit(line_clean, commit_patterns):
                errors.append(f"{filepath.name}: Blind prompt contains post-review fixup commit: '{line_clean}'")

    desc_section_match = re.search(
        r"## (?:Change Description|Document Context / Summary)\s*\n(.*?)(?:\n## (?:Code Diff|Document Diff|Document Under Review)|\n---)",
        content,
        re.DOTALL,
    )
    if desc_section_match:
        for leaked_ident in _check_text_for_reviewer_leak(
            desc_section_match.group(1), reviewer_handle, reviewer_aliases
        ):
            errors.append(f"{filepath.name}: Reviewer identifier '{leaked_ident}' leaked in description/commits")

    return errors


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Validate code/doc JSONL files and blind prompts")
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument(
        "--mode",
        type=ReviewMode,
        choices=tuple(ReviewMode),
        default=ReviewMode.BOTH,
        help="Operating mode: 'code', 'doc', or 'both' (default: both)",
    )
    parser.add_argument("--prompts-dir", type=Path, default=None)
    parser.add_argument("--reviewer-handle", type=str, default="pganssle")
    parser.add_argument(
        "--reviewer-alias",
        action="append",
        default=[],
        help="Additional reviewer display name or alias to check for leaks (repeatable)",
    )
    parser.add_argument(
        "--check-targets",
        "--check-diff-targets",
        dest="check_targets",
        action="store_true",
        default=True,
    )
    parser.add_argument(
        "--no-check-targets",
        "--no-check-diff-targets",
        dest="check_targets",
        action="store_false",
    )
    parser.add_argument("--check-commits", action="store_true", default=True)
    parser.add_argument("--no-check-commits", action="store_false", dest="check_commits")
    args = parser.parse_args(argv)

    commit_patterns = build_post_review_commit_patterns(args.reviewer_handle, args.reviewer_alias)
    has_errors = False

    for f in args.files:
        if f.suffix == ".jsonl":
            with f.open("r", encoding="utf-8") as fp:
                errs: list[str] = []
                count = 0
                for line_no, line in enumerate(fp, start=1):
                    if not line.strip():
                        continue
                    count += 1
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError as e:
                        errs.append(f"{f.name}:{line_no}: Invalid JSON: {e}")
                        continue
                    errs.extend(
                        validate_record(
                            data,
                            line_no,
                            f.name,
                            commit_patterns,
                            check_targets=args.check_targets,
                            check_commits=args.check_commits,
                            mode=args.mode,
                            reviewer_handle=args.reviewer_handle,
                            reviewer_aliases=args.reviewer_alias,
                        )
                    )
                if errs:
                    has_errors = True
                    logger.error("Validation FAILED for %s (%d records, %d errors)", f.name, count, len(errs))
                    for e in errs[:10]:
                        print(f"  - {e}")
                else:
                    logger.info("Validation PASSED for %s (%d records)", f.name, count)

    if args.prompts_dir and args.prompts_dir.exists():
        prompt_files = sorted(args.prompts_dir.glob("*.md"))
        prompt_errors = 0
        for pf in prompt_files:
            errs = validate_blind_prompt(
                pf,
                args.reviewer_handle,
                commit_patterns,
                mode=args.mode,
                reviewer_aliases=args.reviewer_alias,
            )
            if errs:
                has_errors = True
                prompt_errors += len(errs)
                for e in errs:
                    print(f"  - {e}")
        if prompt_errors == 0:
            logger.info("All %d blind prompts in %s PASSED validation.", len(prompt_files), args.prompts_dir)

    if has_errors:
        sys.exit(1)
    logger.info("All validation checks PASSED successfully.")


if __name__ == "__main__":
    main()
