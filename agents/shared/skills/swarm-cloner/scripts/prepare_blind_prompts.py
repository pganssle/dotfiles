#!/usr/bin/env python3
"""Generates clean, zero-leakage blind review prompt packets for code and/or document reviews.

Reads evaluation splits (dev_eval.jsonl, blind_test_eval.jsonl) and formats
individual markdown prompt packets under splits/blind_prompts/<id>.md.

Strict Zero-Leakage Guarantee:
Prompts contain ONLY:
  - Temporal anchor (review_date), era/technical context, and (for docs) doc_type/doc_stage
  - Project/repository/area name & source platform
  - Title & description (sanitized of reviewer identity and aliases)
  - Pre-review commit messages & linked issue context (when applicable)
  - Pre-review unified code/doc diff and/or pre-review document snapshot
Under NO circumstances are ground-truth comments, reviewer identity, or review
verdicts included in the prompt packets.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import enum
import json
import logging
from pathlib import Path
import re
from typing import Any

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger("prepare_blind_prompts")


class ReviewMode(enum.StrEnum):
    CODE = "code"
    DOC = "doc"
    BOTH = "both"


class ReviewType(enum.StrEnum):
    CODE = "code"
    DOC = "doc"


DOC_BEGIN_MARKER = "<!-- BEGIN DOCUMENT UNDER REVIEW -->"
DOC_END_MARKER = "<!-- END DOCUMENT UNDER REVIEW -->"

CODE_PROMPT_TEMPLATE = """# Code Review Request: [{id}] {title}

**Source Platform**: {source_label}
**Project / Repository**: `{project}`
**Review Date (Temporal Anchor)**: {review_date}
**Era & Technical Context**:
{era_context}

---

## Change Description
{description}

{commit_section}{linked_bug_section}---

## Code Diff Under Review

```diff
{diff}
```

---

## Review Instructions for Agent
You are reviewing the proposed change above in the role of an expert senior software engineer and reviewer.
Evaluate this change thoroughly in the context of the project, language version, and temporal era specified.

Format your review with clear file and line anchors, followed by an explanation of the concern and recommended resolution.
"""

DOC_PROMPT_TEMPLATE = """# Document Review Request: [{id}] {title}

**Source Platform**: {source_label}
**Project / Area**: `{project}`
{doc_metadata_lines}**Review Date (Temporal Anchor)**: {review_date}
**Era & Context**:
{era_context}

---

{description_section}{commit_section}{linked_bug_section}{artifact_section}
---

## Review Instructions for Agent
You are reviewing the proposed document above in the role of an expert senior engineer and technical reviewer.
Evaluate this document thoroughly in the context of the project, document type, stage, and temporal era specified.

Format your review with clear section headings and exact quoted passages from the document (or file and line anchors when reviewing a diff), followed by an explanation of the concern, why it matters, and a concrete recommendation or question.
"""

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


def sanitize_metadata_text(
    text: str,
    reviewer_handle: str,
    reviewer_aliases: Sequence[str] = (),
) -> str:
    """Strips reviewer metadata tags and mentions of the reviewer handle/aliases to avoid bias."""
    if not text:
        return ""
    identifiers = [ident.strip() for ident in (reviewer_handle, *reviewer_aliases) if ident and ident.strip()]
    lines: list[str] = []
    for line in text.splitlines():
        if re.match(r"^\s*(APPROVED|R|CC|REQUIRED_REVIEW|REVIEWED_BY)\s*=", line):
            continue
        if DOC_HEADER_REVIEWER_LINE_RE.match(line) and any(
            re.search(rf"\b{re.escape(ident)}\b", line, flags=re.IGNORECASE) for ident in identifiers
        ):
            continue
        if any(re.search(rf"\bReporter:\s*{re.escape(ident)}\b", line, flags=re.IGNORECASE) for ident in identifiers):
            continue
        lines.append(line)
    cleaned = "\n".join(lines)
    for ident in identifiers:
        escaped = re.escape(ident)
        cleaned = re.sub(rf"Note:\s*{escaped}\s+is\s+referenced[^\n]*\n?", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(rf"@{escaped}\b", "@reviewer", cleaned, flags=re.IGNORECASE)
        if ident != reviewer_handle:
            cleaned = re.sub(rf"\b{escaped}\b", "[reviewer]", cleaned, flags=re.IGNORECASE)
    return cleaned


def sanitize_document_text(
    text: str,
    reviewer_handle: str,
    reviewer_aliases: Sequence[str] = (),
    commit_patterns: Sequence[re.Pattern[str]] = (),
) -> str:
    """Strips reviewer-leaking header lines and post-review changelog entries from a document."""
    if not text:
        return ""
    identifiers = [ident.strip() for ident in (reviewer_handle, *reviewer_aliases) if ident and ident.strip()]
    cleaned_lines: list[str] = []
    in_changelog_section = False

    for line in text.splitlines():
        stripped = line.strip()
        if re.match(r"^#{1,6}\s+", stripped):
            in_changelog_section = bool(
                re.search(r"\b(?:revision\s+history|changelog|change\s+log|document\s+history)\b", stripped, re.I)
            )

        if DOC_HEADER_REVIEWER_LINE_RE.match(line) and any(
            re.search(rf"\b{re.escape(ident)}\b", line, flags=re.IGNORECASE) for ident in identifiers
        ):
            continue

        if in_changelog_section and any(p.search(stripped) for p in commit_patterns):
            continue

        if any(
            re.search(rf"\b(?:per|from|after)\s+{re.escape(ident)}(?:'s)?\s+(?:review|feedback|comments?)\b", line, re.I)
            for ident in identifiers
        ):
            continue

        sanitized_line = line
        for ident in identifiers:
            escaped = re.escape(ident)
            sanitized_line = re.sub(rf"@{escaped}\b", "@reviewer", sanitized_line, flags=re.IGNORECASE)
        cleaned_lines.append(sanitized_line)

    return "\n".join(cleaned_lines)


def format_commit_section(commit_messages: Any, commit_patterns: Sequence[re.Pattern[str]]) -> str:
    if not commit_messages:
        return ""
    msgs = [commit_messages] if isinstance(commit_messages, str) else list(commit_messages)
    cleaned: list[str] = []
    for msg in msgs:
        if not msg:
            continue
        msg_str = str(msg).strip()
        if not any(p.search(msg_str) for p in commit_patterns):
            cleaned.append(msg_str)
    if not cleaned:
        return ""
    lines = ["## Commit Messages"] + [f"- {m}" for m in cleaned]
    return "\n".join(lines) + "\n\n"


def format_linked_bug_section(
    bug_id: str | None,
    bug_context: str | None,
    reviewer_handle: str,
    reviewer_aliases: Sequence[str] = (),
) -> str:
    if not bug_id and not bug_context:
        return ""
    out = ["## Linked Issue Context"]
    if bug_id:
        out.append(f"**Reference**: `{bug_id}`")
    if bug_context and bug_context.strip():
        cleaned = sanitize_metadata_text(bug_context.strip(), reviewer_handle, reviewer_aliases)
        if cleaned.strip():
            out.append(cleaned.strip())
    return "\n\n".join(out) + "\n\n"


def infer_record_review_type(record: Mapping[str, Any]) -> ReviewType:
    explicit = str(record.get("review_type", "")).strip().lower()
    if explicit == ReviewType.DOC:
        return ReviewType.DOC
    if explicit == ReviewType.CODE:
        return ReviewType.CODE
    if str(record.get("document", "")).strip() and not str(record.get("diff", "")).strip():
        return ReviewType.DOC
    return ReviewType.CODE


def format_source_label(source: str, review_type: ReviewType) -> str:
    source_lower = source.lower()
    if review_type == ReviewType.DOC:
        if source_lower in ("gdocs", "google_docs", "google-docs"):
            return "Google Docs"
        if source_lower == "github":
            return "GitHub Document Pull Request"
        if source_lower in ("discourse", "mailing_list", "mailing-list"):
            return "Technical Forum / Mailing List RFC"
        return "Document Review"
    return "Pull Request" if source_lower == "github" else "Code Review Change"


def build_doc_artifact_section(
    diff: str,
    document: str,
    reviewer_handle: str,
    reviewer_aliases: Sequence[str],
    commit_patterns: Sequence[re.Pattern[str]],
) -> str:
    parts: list[str] = []
    if diff.strip():
        parts.append(f"## Document Diff Under Review\n\n```diff\n{diff.strip()}\n```")
    if document.strip():
        sanitized_doc = sanitize_document_text(document.strip(), reviewer_handle, reviewer_aliases, commit_patterns)
        heading = "## Full Pre-Review Document Context" if diff.strip() else "## Document Under Review"
        parts.append(f"{heading}\n\n{DOC_BEGIN_MARKER}\n{sanitized_doc}\n{DOC_END_MARKER}")
    return "\n\n---\n\n".join(parts) + "\n"


def generate_blind_prompt(
    record: Mapping[str, Any],
    reviewer_handle: str,
    commit_patterns: Sequence[re.Pattern[str]],
    reviewer_aliases: Sequence[str] = (),
) -> str:
    review_type = infer_record_review_type(record)
    rec_id = record.get("id", "unknown-id")
    default_title = "Untitled document" if review_type == ReviewType.DOC else "Untitled change"
    title = str(record.get("title", default_title)).strip()
    source = str(record.get("source", "doc" if review_type == ReviewType.DOC else "github")).lower()
    source_label = format_source_label(source, review_type)
    project = str(record.get("project", "unknown-project")).strip()
    review_date = str(record.get("review_date", "Unknown date")).strip()
    era_context = str(record.get("era_context", "Modern software development environment.")).strip()
    raw_description = str(record.get("description", "")).strip()
    description = sanitize_metadata_text(raw_description, reviewer_handle, reviewer_aliases)
    diff = str(record.get("diff", "")).strip()
    document = str(record.get("document", "")).strip()

    commit_sec = format_commit_section(record.get("commit_messages"), commit_patterns)
    bug_sec = format_linked_bug_section(
        record.get("linked_bug_id"),
        record.get("linked_bug_context"),
        reviewer_handle,
        reviewer_aliases,
    )

    if review_type == ReviewType.DOC:
        doc_meta_lines: list[str] = []
        if record.get("doc_type"):
            doc_meta_lines.append(f"**Document Type**: `{str(record['doc_type']).strip()}`\n")
        if record.get("doc_stage"):
            doc_meta_lines.append(f"**Document Stage**: `{str(record['doc_stage']).strip()}`\n")
        desc_sec = f"## Document Context / Summary\n{description}\n\n" if description.strip() else ""
        artifact_sec = build_doc_artifact_section(diff, document, reviewer_handle, reviewer_aliases, commit_patterns)
        return DOC_PROMPT_TEMPLATE.format(
            id=rec_id,
            title=title,
            source_label=source_label,
            project=project,
            doc_metadata_lines="".join(doc_meta_lines),
            review_date=review_date,
            era_context=era_context,
            description_section=desc_sec,
            commit_section=commit_sec,
            linked_bug_section=bug_sec,
            artifact_section=artifact_sec,
        )

    return CODE_PROMPT_TEMPLATE.format(
        id=rec_id,
        title=title,
        source_label=source_label,
        project=project,
        review_date=review_date,
        era_context=era_context,
        description=description or "*No description provided.*",
        commit_section=commit_sec,
        linked_bug_section=bug_sec,
        diff=diff,
    )


def process_split_file(
    split_path: Path,
    split_name: str,
    output_dir: Path,
    manifest: list[dict[str, Any]],
    reviewer_handle: str,
    commit_patterns: Sequence[re.Pattern[str]],
    mode: ReviewMode = ReviewMode.BOTH,
    reviewer_aliases: Sequence[str] = (),
) -> int:
    if not split_path.exists():
        logger.warning("Split file does not exist: %s", split_path)
        return 0

    count = 0
    with split_path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as e:
                logger.error("Error decoding %s:%d: %s", split_path, line_no, e)
                continue

            if not isinstance(record, Mapping):
                continue

            rec_id = record.get("id")
            if not rec_id:
                continue

            review_type = infer_record_review_type(record)
            if mode != ReviewMode.BOTH and review_type != mode:
                continue

            safe_id = re.sub(r"[^\w\-.]", "_", str(rec_id))
            out_file = output_dir / f"{safe_id}.md"
            prompt_text = generate_blind_prompt(record, reviewer_handle, commit_patterns, reviewer_aliases)
            out_file.write_text(prompt_text, encoding="utf-8")

            diff_text = str(record.get("diff", ""))
            doc_text = str(record.get("document", ""))
            count += 1
            manifest.append({
                "id": rec_id,
                "review_type": str(review_type),
                "artifact_format": record.get("artifact_format"),
                "doc_type": record.get("doc_type"),
                "doc_stage": record.get("doc_stage"),
                "split": split_name,
                "file_path": str(out_file),
                "source": record.get("source"),
                "project": record.get("project"),
                "review_date": record.get("review_date"),
                "diff_lines": len(diff_text.splitlines()) if diff_text.strip() else 0,
                "document_lines": len(doc_text.splitlines()) if doc_text.strip() else 0,
                "document_words": len(doc_text.split()) if doc_text.strip() else 0,
                "ground_truth_comment_count": len(record.get("ground_truth_comments", [])),
            })

    logger.info("Generated %d blind prompts from %s (%s)", count, split_path.name, split_name)
    return count


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Generate blind evaluation prompts from dataset splits")
    parser.add_argument(
        "--mode",
        type=ReviewMode,
        choices=tuple(ReviewMode),
        default=ReviewMode.BOTH,
        help="Operating mode filter: 'code', 'doc', or 'both' (default: both)",
    )
    parser.add_argument("--dev-split", type=Path, default=Path("splits/dev_eval.jsonl"))
    parser.add_argument("--test-split", type=Path, default=Path("splits/blind_test_eval.jsonl"))
    parser.add_argument("--output-dir", type=Path, default=Path("splits/blind_prompts"))
    parser.add_argument("--reviewer-handle", type=str, default="pganssle")
    parser.add_argument(
        "--reviewer-alias",
        action="append",
        default=[],
        help="Additional reviewer display name or alias to scrub from prompts (repeatable)",
    )
    args = parser.parse_args(argv)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest: list[dict[str, Any]] = []
    commit_patterns = build_post_review_commit_patterns(args.reviewer_handle, args.reviewer_alias)

    total_dev = process_split_file(
        args.dev_split,
        "dev_eval",
        args.output_dir,
        manifest,
        args.reviewer_handle,
        commit_patterns,
        mode=args.mode,
        reviewer_aliases=args.reviewer_alias,
    )
    total_test = process_split_file(
        args.test_split,
        "blind_test_eval",
        args.output_dir,
        manifest,
        args.reviewer_handle,
        commit_patterns,
        mode=args.mode,
        reviewer_aliases=args.reviewer_alias,
    )

    manifest_path = args.output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Blind prompt generation complete: {total_dev} dev prompts, {total_test} blind test prompts.")


if __name__ == "__main__":
    main()
