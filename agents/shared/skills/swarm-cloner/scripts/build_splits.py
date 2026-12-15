#!/usr/bin/env python3
"""Builds, normalizes, validates, and stratifies a code and/or document review corpus.

Reads raw reviews mined from code review platforms (GitHub, GitLab, Gerrit, or
internal review tools) and/or document review platforms (Google Docs, repo-hosted
RFCs/PEPs/Markdown docs, Discourse/mailing lists), normalizes their schemas,
strips post-review fixup commits and author resolution replies, enriches era
context, deduplicates records, and stratifies them into:
  - train_reference.jsonl (~50%)
  - dev_eval.jsonl (~25%)
  - blind_test_eval.jsonl (~25%)

Supports three operating modes via `--mode`:
  - `code`: Code review records only (`review_type == "code"`)
  - `doc`: Document review records only (`review_type == "doc"`)
  - `both`: Combined code + document corpus, stratified across
    `(review_type, source, recency_era)`

Features Split ID Lock:
When rebuilding splits, preserves the exact ID partition assignments already
in train_reference.jsonl, dev_eval.jsonl, and blind_test_eval.jsonl so downstream
taxonomy and skill work remains 100% leak-free and stable.
"""

from __future__ import annotations

import argparse
import collections
from collections.abc import Mapping, Sequence
import enum
import json
import logging
from pathlib import Path
import random
import re
import sys
from typing import Any

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger("build_splits")


class ReviewMode(enum.StrEnum):
    CODE = "code"
    DOC = "doc"
    BOTH = "both"


class ReviewType(enum.StrEnum):
    CODE = "code"
    DOC = "doc"


class ArtifactFormat(enum.StrEnum):
    DIFF = "diff"
    DOCUMENT = "document"
    DIFF_WITH_DOCUMENT = "diff_with_document"


DOC_SOURCES: frozenset[str] = frozenset({
    "doc",
    "docs",
    "gdocs",
    "google_docs",
    "google-docs",
    "confluence",
    "notion",
    "quip",
    "rfc",
    "pep",
    "discourse",
    "mailing_list",
    "mailing-list",
})

AUTHOR_REPLY_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"^(?:Done|Fixed|Moved to|Switched to|Updated|Changed to|Resolved|Removed|Added|Addressing|Rebased|Marked as resolved)\b",
        re.I,
    ),
    re.compile(r"^(?:The .* has been (?:exempted|updated|fixed|removed|changed))\b", re.I),
)

ADMIN_COMMENT_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"^(?:Replaced by #|I believe this is a duplicate of #|duplicate of #|I think we already did that|Closing in favor of|Superceded by|Superseded by|This is not going to be relevant after)",
        re.I,
    ),
    re.compile(r"^(?:Thanks for this .* looks great to me)", re.I),
    re.compile(r"^(?:Closing this|LGTM\b|Looks good to me\b)", re.I),
    re.compile(r"^(?:SGTM|\+1|Great doc|Looks great|Nice work|Approved|Thanks)[!.\s]*$", re.I),
    re.compile(r"^(?:Let's|Let us)\s+(?:discuss|chat|sync)\s+(?:offline|in\s+.*(?:sync|meeting))\b.*$", re.I),
)

DOC_HEADER_REVIEWER_LINE_RE = re.compile(
    r"^\s*(?:\|\s*)?(?:[*_]{0,2})(?:Reviewers?|Approvers?|LGTM|Reviewed\s+by|Sign-?off)(?:[*_]{0,2})\s*(?::|\|)",
    re.I,
)


def build_post_review_commit_patterns(
    reviewer_handle: str,
    reviewer_aliases: Sequence[str] = (),
) -> tuple[re.Pattern[str], ...]:
    """Builds regex patterns matching post-review fixup commits that leak feedback."""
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
    """Returns True if commit message appears to be a post-review fixup."""
    msg_str = str(msg).strip()
    return any(p.search(msg_str) for p in patterns)


def sanitize_document_text(
    text: str,
    reviewer_identifiers: Sequence[str],
    commit_patterns: Sequence[re.Pattern[str]],
) -> str:
    """Strips reviewer-identifying metadata headers and post-review changelog entries from a document."""
    if not text:
        return ""
    cleaned_lines: list[str] = []
    in_changelog_section = False

    for line in text.splitlines():
        stripped = line.strip()
        if re.match(r"^#{1,6}\s+", stripped):
            in_changelog_section = bool(
                re.search(r"\b(?:revision\s+history|changelog|change\s+log|document\s+history)\b", stripped, re.I)
            )
        if DOC_HEADER_REVIEWER_LINE_RE.match(line) and any(
            re.search(rf"\b{re.escape(ident)}\b", line, flags=re.IGNORECASE) for ident in reviewer_identifiers
        ):
            continue
        if in_changelog_section and any(p.search(stripped) for p in commit_patterns):
            continue
        if any(
            re.search(rf"\b(?:per|from|after)\s+{re.escape(ident)}(?:'s)?\s+(?:review|feedback|comments?)\b", line, re.I)
            for ident in reviewer_identifiers
        ):
            continue
        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def is_author_resolution_reply(comment_text: str) -> bool:
    """Returns True if comment is an author-side reply describing a fix rather than a reviewer comment."""
    cmt_str = str(comment_text).strip()
    return any(p.search(cmt_str) for p in AUTHOR_REPLY_PATTERNS)


def is_administrative_comment(comment_text: str) -> bool:
    """Returns True if comment is purely administrative/social with no substantive review content."""
    cmt_str = str(comment_text).strip()
    return any(p.search(cmt_str) for p in ADMIN_COMMENT_PATTERNS)


def has_substantive_comments(record: Mapping[str, Any]) -> bool:
    """Checks if record contains at least one substantive code/design/doc review comment."""
    cmts = record.get("ground_truth_comments", [])
    if not cmts:
        return False
    return any(not is_administrative_comment(c.get("comment", "")) for c in cmts)


def infer_era_context(review_date: str, project: str, review_type: ReviewType) -> str:
    """Infers era and technical context if missing in raw data."""
    year = 2026
    m = re.match(r"^(\d{4})", review_date)
    if m:
        try:
            year = int(m.group(1))
        except ValueError:
            pass

    proj_lower = project.lower()
    if "dateutil" in proj_lower and year < 2020:
        return (
            f"{year} {project} codebase. "
            "Dual Python 2.7 and Python 3.x compatibility required. "
            "Strict backwards compatibility."
        )
    if any(p in proj_lower for p in ("zoneinfo", "cpython")):
        return (
            f"{year} CPython standard library / PEP 615 zoneinfo. "
            "Python 3.9+ standard library and C-API conventions."
        )
    if any(p in proj_lower for p in ("setuptools", "build", "wheel", "packaging")):
        return (
            f"{year} Python packaging ecosystem ({project}). "
            "Standards compliance (PEP 517/518/621), build backends, cross-platform support."
        )
    if review_type == ReviewType.DOC:
        return f"{year} {project} technical document review context."
    return f"{year} {project} development environment."


def infer_review_type(
    raw: Mapping[str, Any],
    source: str,
    diff: str,
    document: str,
    default_review_type: ReviewType | None,
) -> ReviewType | None:
    """Determines whether a raw record is a code review or document review."""
    explicit = raw.get("review_type")
    if explicit is not None and str(explicit).strip():
        normalized = str(explicit).strip().lower()
        if normalized == ReviewType.CODE:
            return ReviewType.CODE
        if normalized == ReviewType.DOC:
            return ReviewType.DOC
        logger.warning("Skipping record with unknown review_type '%s'", explicit)
        return None

    if default_review_type is not None:
        if default_review_type == ReviewType.CODE and document.strip() and not diff.strip():
            return ReviewType.DOC
        return default_review_type

    if document.strip() and not diff.strip():
        return ReviewType.DOC
    if source in DOC_SOURCES or raw.get("doc_type") or raw.get("doc_stage"):
        return ReviewType.DOC
    return ReviewType.CODE


def determine_artifact_format(diff: str, document: str) -> ArtifactFormat:
    """Determines artifact format from presence of diff and/or document body."""
    has_diff = bool(diff.strip())
    has_document = bool(document.strip())
    if has_diff and has_document:
        return ArtifactFormat.DIFF_WITH_DOCUMENT
    if has_document:
        return ArtifactFormat.DOCUMENT
    return ArtifactFormat.DIFF


def normalize_comment(raw_cmt: Mapping[str, Any]) -> dict[str, Any]:
    """Normalizes an individual code or document review comment object."""
    comment_text = raw_cmt.get("comment", "") or raw_cmt.get("body", "") or raw_cmt.get("text", "")
    file_path = raw_cmt.get("file", "") or raw_cmt.get("path", "") or raw_cmt.get("filename", "")
    line_num = raw_cmt.get("line") or raw_cmt.get("original_line") or raw_cmt.get("line_number")

    if line_num is not None:
        try:
            line_num = int(line_num)
        except (ValueError, TypeError):
            line_num = None

    code_context = raw_cmt.get("code_context", "") or raw_cmt.get("diff_hunk", "") or raw_cmt.get("context", "")
    section = raw_cmt.get("section", "") or raw_cmt.get("heading", "")
    quoted_text = (
        raw_cmt.get("quoted_text", "")
        or raw_cmt.get("quoted_file_content", "")
        or raw_cmt.get("quotedFileContent", "")
        or raw_cmt.get("anchor_text", "")
    )
    thread_context = raw_cmt.get("thread_context", "") or raw_cmt.get("replies", "")
    category = raw_cmt.get("category", "")
    severity = raw_cmt.get("severity", "")

    return {
        "file": str(file_path).strip() if file_path else "",
        "line": line_num,
        "code_context": str(code_context).strip() if code_context else "",
        "section": str(section).strip() if section else "",
        "quoted_text": str(quoted_text).strip() if quoted_text else "",
        "comment": str(comment_text).strip(),
        "thread_context": str(thread_context).strip() if thread_context else "",
        "category": str(category).strip() if category else None,
        "severity": str(severity).strip() if severity else None,
    }


def normalize_record(
    raw: Mapping[str, Any],
    default_source: str,
    commit_patterns: Sequence[re.Pattern[str]],
    default_review_type: ReviewType | None = None,
    reviewer_identifiers: Sequence[str] = (),
) -> dict[str, Any] | None:
    """Normalizes and validates a single code or document review record."""
    source = str(raw.get("source", default_source)).strip().lower() or default_source

    raw_id = raw.get("id") or raw.get("pr_number") or raw.get("number") or raw.get("doc_id")
    if not raw_id:
        return None
    record_id = str(raw_id).strip()
    if source == "github" and not record_id.startswith("gh-"):
        record_id = f"gh-{record_id}"

    diff = str(raw.get("diff", "") or raw.get("patch", "") or "")
    document = str(
        raw.get("document", "")
        or raw.get("doc_content", "")
        or raw.get("document_text", "")
        or raw.get("content", "")
        or ""
    )
    if document.strip() and reviewer_identifiers:
        document = sanitize_document_text(document, reviewer_identifiers, commit_patterns)

    review_type = infer_review_type(raw, source, diff, document, default_review_type)
    if review_type is None:
        return None

    if review_type == ReviewType.CODE and not diff.strip():
        return None
    if review_type == ReviewType.DOC and not (diff.strip() or document.strip()):
        return None

    artifact_format = determine_artifact_format(diff, document)

    review_date = raw.get("review_date", "") or raw.get("date", "") or raw.get("created_at", "")
    if review_date:
        m = re.search(r"(\d{4}-\d{2}-\d{2})", str(review_date))
        review_date = m.group(1) if m else "2025-01-01"
    else:
        review_date = "2025-01-01"

    project = (
        raw.get("project", "")
        or raw.get("repo", "")
        or raw.get("repository", "")
        or raw.get("area", "")
        or "unknown/project"
    )
    era_context = str(raw.get("era_context", "")).strip() or infer_era_context(review_date, str(project), review_type)
    default_title = "Untitled document" if review_type == ReviewType.DOC else "Untitled change"
    title = raw.get("title", "") or raw.get("subject", "") or default_title
    description = raw.get("description", "") or raw.get("summary", "") or raw.get("body", "") or ""

    raw_comments = raw.get("ground_truth_comments") or raw.get("comments") or []
    if not isinstance(raw_comments, list):
        raw_comments = []

    normalized_comments: list[dict[str, Any]] = []
    for cmt in raw_comments:
        if isinstance(cmt, Mapping):
            nc = normalize_comment(cmt)
            if nc["comment"] and not is_author_resolution_reply(nc["comment"]):
                normalized_comments.append(nc)
        elif isinstance(cmt, str) and cmt.strip():
            c_text = cmt.strip()
            if not is_author_resolution_reply(c_text):
                normalized_comments.append({
                    "file": "",
                    "line": None,
                    "code_context": "",
                    "section": "",
                    "quoted_text": "",
                    "comment": c_text,
                    "thread_context": "",
                    "category": None,
                    "severity": None,
                })

    if not normalized_comments:
        return None

    raw_commit_messages = raw.get("commit_messages")
    if isinstance(raw_commit_messages, str):
        raw_commit_messages = [raw_commit_messages]
    elif not isinstance(raw_commit_messages, list):
        raw_commit_messages = []

    cleaned_commit_messages = [
        str(cmsg).strip()
        for cmsg in raw_commit_messages
        if cmsg and not is_post_review_commit(str(cmsg), commit_patterns)
    ]

    linked_bug_id = raw.get("linked_bug_id") or raw.get("bug_id") or raw.get("issue_id") or ""
    linked_bug_context = raw.get("linked_bug_context") or raw.get("bug_context") or raw.get("issue_context") or ""
    url = raw.get("url") or raw.get("html_url") or ""
    pr_number = raw.get("pr_number") or raw.get("number")
    revision_id = raw.get("revision_id") or raw.get("snapshot_id") or raw.get("commit_id") or ""
    author = raw.get("author") or raw.get("owner") or ""
    doc_type = raw.get("doc_type") or ""
    doc_stage = raw.get("doc_stage") or ""

    record: dict[str, Any] = {
        "id": record_id,
        "review_type": str(review_type),
        "artifact_format": str(artifact_format),
        "source": source,
        "review_date": review_date,
        "era_context": era_context,
        "project": str(project).strip(),
        "url": str(url) if url else None,
        "pr_number": pr_number,
        "revision_id": str(revision_id).strip() if revision_id else None,
        "author": str(author) if author else None,
        "title": str(title).strip(),
        "description": str(description).strip(),
        "commit_messages": cleaned_commit_messages,
        "linked_bug_id": str(linked_bug_id).strip() if linked_bug_id else None,
        "linked_bug_context": str(linked_bug_context).strip() if linked_bug_context else "",
        "diff": diff,
        "document": document,
        "ground_truth_comments": normalized_comments,
        "metadata": {
            "comment_count": len(normalized_comments),
            "diff_lines": len(diff.splitlines()) if diff.strip() else 0,
            "document_lines": len(document.splitlines()) if document.strip() else 0,
            "document_words": len(document.split()) if document.strip() else 0,
        },
    }
    if review_type == ReviewType.DOC or doc_type or doc_stage:
        record["doc_type"] = str(doc_type).strip() if doc_type else None
        record["doc_stage"] = str(doc_stage).strip() if doc_stage else None

    return record


def load_and_normalize_file(
    filepath: Path,
    default_source: str,
    commit_patterns: Sequence[re.Pattern[str]],
    default_review_type: ReviewType | None = None,
    reviewer_identifiers: Sequence[str] = (),
) -> list[dict[str, Any]]:
    """Loads a JSONL file and normalizes all valid records."""
    if not filepath.exists():
        logger.warning("File does not exist: %s", filepath)
        return []

    records: list[dict[str, Any]] = []
    with filepath.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError as e:
                logger.error("JSON decode error in %s:%d: %s", filepath, line_no, e)
                continue

            if not isinstance(data, Mapping):
                logger.error("Non-object JSON record in %s:%d", filepath, line_no)
                continue

            rec = normalize_record(
                data,
                default_source=default_source,
                commit_patterns=commit_patterns,
                default_review_type=default_review_type,
                reviewer_identifiers=reviewer_identifiers,
            )
            if rec:
                records.append(rec)
    logger.info("Loaded %d valid records from %s", len(records), filepath)
    return records


def get_stratum_key(rec: Mapping[str, Any]) -> tuple[str, str, str]:
    """Computes stratification key (review_type, source, recency_era)."""
    review_type = str(rec.get("review_type", ReviewType.CODE))
    source = str(rec["source"])
    year = 2026
    m = re.match(r"^(\d{4})", str(rec["review_date"]))
    if m:
        try:
            year = int(m.group(1))
        except ValueError:
            pass

    if year >= 2024:
        recency = "recent (>=2024)"
    elif year >= 2020:
        recency = "mid (2020-2023)"
    else:
        recency = "historical (<2020)"
    return (review_type, source, recency)


def stratify_dataset(
    records: Sequence[dict[str, Any]],
    train_ratio: float = 0.50,
    dev_ratio: float = 0.25,
    test_ratio: float = 0.25,
    seed: int = 42,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Stratifies records across review_type, source, and recency with deterministic RNG."""
    del test_ratio  # Derived as remainder (1 - train_ratio - dev_ratio)
    rng = random.Random(seed)
    strata: dict[tuple[str, str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    for r in records:
        strata[get_stratum_key(r)].append(r)

    train_split: list[dict[str, Any]] = []
    dev_split: list[dict[str, Any]] = []
    test_split: list[dict[str, Any]] = []

    for key in sorted(strata.keys()):
        items = list(strata[key])
        rng.shuffle(items)
        n = len(items)
        if n == 1:
            train_split.append(items[0])
        elif n == 2:
            train_split.append(items[0])
            if len(dev_split) <= len(test_split):
                dev_split.append(items[1])
            else:
                test_split.append(items[1])
        elif n == 3:
            train_split.append(items[0])
            dev_split.append(items[1])
            test_split.append(items[2])
        else:
            n_train = max(1, round(n * train_ratio))
            n_dev = max(1, round(n * dev_ratio))
            n_test = max(1, n - n_train - n_dev)
            while n_train + n_dev + n_test > n:
                if n_train > 1 and n_train >= n_dev and n_train >= n_test:
                    n_train -= 1
                elif n_dev > 1 and n_dev >= n_test:
                    n_dev -= 1
                elif n_test > 1:
                    n_test -= 1
                else:
                    break
            train_split.extend(items[:n_train])
            dev_split.extend(items[n_train : n_train + n_dev])
            test_split.extend(items[n_train + n_dev :])

    rng.shuffle(train_split)
    rng.shuffle(dev_split)
    rng.shuffle(test_split)
    return train_split, dev_split, test_split


def load_locked_splits(lock_dir: Path) -> dict[str, list[str]] | None:
    """Loads existing split ID assignments if present to lock partitions."""
    train_file = lock_dir / "train_reference.jsonl"
    dev_file = lock_dir / "dev_eval.jsonl"
    test_file = lock_dir / "blind_test_eval.jsonl"

    if not (train_file.exists() and dev_file.exists() and test_file.exists()):
        return None

    def read_ids(filepath: Path) -> list[str]:
        ids: list[str] = []
        with filepath.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    if "id" in data:
                        ids.append(data["id"])
                except json.JSONDecodeError:
                    pass
        return ids

    return {
        "train": read_ids(train_file),
        "dev": read_ids(dev_file),
        "test": read_ids(test_file),
    }


def write_jsonl(records: Sequence[Mapping[str, Any]], filepath: Path) -> None:
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with filepath.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    logger.info("Saved %d records to %s", len(records), filepath)


def filter_records_by_mode(records: Sequence[dict[str, Any]], mode: ReviewMode) -> list[dict[str, Any]]:
    """Filters normalized records according to the selected operating mode."""
    if mode == ReviewMode.BOTH:
        return list(records)
    return [r for r in records if r.get("review_type") == mode]


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Build and stratify code/doc review corpus with split lock")
    parser.add_argument(
        "--mode",
        type=ReviewMode,
        choices=tuple(ReviewMode),
        default=ReviewMode.BOTH,
        help="Operating mode: 'code', 'doc', or 'both' (default: both)",
    )
    parser.add_argument("--github", type=Path, default=None, help="Raw GitHub code review JSONL path")
    parser.add_argument(
        "--code-raw",
        nargs="*",
        type=Path,
        default=[],
        help="Additional raw code review JSONL path(s) (e.g., Gerrit, GitLab, snapshot-based review tools)",
    )
    parser.add_argument(
        "--doc-raw",
        nargs="*",
        type=Path,
        default=[],
        help="Raw document review JSONL path(s) (e.g., Google Docs, RFCs, PEPs, Markdown docs)",
    )
    parser.add_argument(
        "--extra-raw",
        nargs="*",
        type=Path,
        default=[],
        help="Additional raw review JSONL path(s) whose review_type is inferred per record",
    )
    parser.add_argument("--output-dir", type=Path, default=Path("splits"))
    parser.add_argument("--curated-output", type=Path, default=Path("curated/all_reviews_curated.jsonl"))
    parser.add_argument("--reviewer-handle", type=str, default="pganssle")
    parser.add_argument(
        "--reviewer-alias",
        action="append",
        default=[],
        help="Additional reviewer display name or alias to scrub from fixup commits (repeatable)",
    )
    parser.add_argument("--lock-splits", action="store_true", default=True)
    parser.add_argument("--no-lock-splits", action="store_false", dest="lock_splits")
    parser.add_argument("--lock-splits-dir", type=Path, default=None)
    parser.add_argument("--train-ratio", type=float, default=0.50)
    parser.add_argument("--dev-ratio", type=float, default=0.25)
    parser.add_argument("--test-ratio", type=float, default=0.25)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    reviewer_identifiers = tuple(
        ident.strip() for ident in (args.reviewer_handle, *args.reviewer_alias) if ident and ident.strip()
    )
    commit_patterns = build_post_review_commit_patterns(args.reviewer_handle, args.reviewer_alias)
    all_raw_records: list[dict[str, Any]] = []

    no_explicit_inputs = not (args.github or args.code_raw or args.doc_raw or args.extra_raw)
    if args.github is not None:
        all_raw_records.extend(
            load_and_normalize_file(
                args.github,
                "github",
                commit_patterns,
                default_review_type=ReviewType.CODE,
                reviewer_identifiers=reviewer_identifiers,
            )
        )
    elif no_explicit_inputs and args.mode in (ReviewMode.CODE, ReviewMode.BOTH):
        all_raw_records.extend(
            load_and_normalize_file(
                Path("raw/github_reviews.jsonl"),
                "github",
                commit_patterns,
                default_review_type=ReviewType.CODE,
                reviewer_identifiers=reviewer_identifiers,
            )
        )

    for code_file in args.code_raw:
        all_raw_records.extend(
            load_and_normalize_file(
                code_file,
                "code_review",
                commit_patterns,
                default_review_type=ReviewType.CODE,
                reviewer_identifiers=reviewer_identifiers,
            )
        )

    if args.doc_raw:
        for doc_file in args.doc_raw:
            all_raw_records.extend(
                load_and_normalize_file(
                    doc_file,
                    "doc",
                    commit_patterns,
                    default_review_type=ReviewType.DOC,
                    reviewer_identifiers=reviewer_identifiers,
                )
            )
    elif no_explicit_inputs and args.mode in (ReviewMode.DOC, ReviewMode.BOTH):
        default_doc_path = Path("raw/doc_reviews.jsonl")
        if args.mode == ReviewMode.DOC or default_doc_path.exists():
            all_raw_records.extend(
                load_and_normalize_file(
                    default_doc_path,
                    "doc",
                    commit_patterns,
                    default_review_type=ReviewType.DOC,
                    reviewer_identifiers=reviewer_identifiers,
                )
            )

    for extra_file in args.extra_raw:
        all_raw_records.extend(
            load_and_normalize_file(
                extra_file,
                "other",
                commit_patterns,
                default_review_type=None,
                reviewer_identifiers=reviewer_identifiers,
            )
        )

    filtered_records = filter_records_by_mode(all_raw_records, args.mode)
    if len(filtered_records) != len(all_raw_records):
        logger.info(
            "Mode '%s' filtered records from %d to %d",
            args.mode,
            len(all_raw_records),
            len(filtered_records),
        )

    if not filtered_records:
        logger.warning("No records loaded matching mode '%s'. Exiting.", args.mode)
        sys.exit(0)

    deduped: dict[str, dict[str, Any]] = {}
    for r in filtered_records:
        rid = r["id"]
        if rid not in deduped or len(r["ground_truth_comments"]) > len(deduped[rid]["ground_truth_comments"]):
            deduped[rid] = r

    unique_records = list(deduped.values())
    write_jsonl(unique_records, args.curated_output)

    lock_dir = args.lock_splits_dir if args.lock_splits_dir else args.output_dir
    locked_splits = load_locked_splits(lock_dir) if args.lock_splits else None

    if locked_splits:
        record_map = {r["id"]: r for r in unique_records}
        train_split = [record_map[rid] for rid in locked_splits["train"] if rid in record_map]
        dev_split = [
            record_map[rid]
            for rid in locked_splits["dev"]
            if rid in record_map and has_substantive_comments(record_map[rid])
        ]
        test_split = [
            record_map[rid]
            for rid in locked_splits["test"]
            if rid in record_map and has_substantive_comments(record_map[rid])
        ]
        locked_all = set(locked_splits["train"]) | set(locked_splits["dev"]) | set(locked_splits["test"])
        unassigned = [r for r in unique_records if r["id"] not in locked_all]
        if unassigned:
            nt, nd, nte = stratify_dataset(unassigned, args.train_ratio, args.dev_ratio, args.test_ratio, args.seed)
            train_split.extend(nt)
            dev_split.extend([r for r in nd if has_substantive_comments(r)])
            test_split.extend([r for r in nte if has_substantive_comments(r)])
    else:
        train_split, dev_split, test_split = stratify_dataset(
            unique_records, args.train_ratio, args.dev_ratio, args.test_ratio, args.seed
        )
        dev_split = [r for r in dev_split if has_substantive_comments(r)]
        test_split = [r for r in test_split if has_substantive_comments(r)]

    write_jsonl(train_split, args.output_dir / "train_reference.jsonl")
    write_jsonl(dev_split, args.output_dir / "dev_eval.jsonl")
    write_jsonl(test_split, args.output_dir / "blind_test_eval.jsonl")


if __name__ == "__main__":
    main()
