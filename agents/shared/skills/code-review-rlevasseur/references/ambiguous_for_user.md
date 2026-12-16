# Ambiguous Findings Queue (Best-Effort Boundary Calibrations)

Each entry records a plausible reviewer finding where the corpus offers
competing principles. Best-effort calls are encoded in the skill suite.

## AMB-001 — Strict 1-2 Sentence Description Formatting on Other Authors' PRs

*   Competing principles: Personal rule (1-2 prose sentences, no bullet points,
    72-column wrap) vs. observed behavior on other authors' changes.
*   Question: Should the clone enforce strict 1-2 sentence formatting on other
    authors' descriptions? (a) never, (b) only on the user's own agent's
    changes, (c) always.
*   Best-effort call: (b). Enforce strict formatting only on the user's own
    agent's changes; on all other authors' changes, only flag descriptions that
    lack the "why" or restate the diff ("diff-slop").

## AMB-002 — Validation Checks in CI Scripts (Strict Failure vs Warning)

*   Competing principles: Fail-fast validation vs. avoiding CI breakage for
    non-critical missing metrics.
*   Best-effort call: Warn if non-critical; do not block prematurely when
    rolling out new checks.

## AMB-003 — API Minimalism vs Completeness in Wrappers

*   Competing principles: API minimalism (leave optional parameters out until
    needed) vs API completeness (expose all underlying parameters).
*   Best-effort call: Leave out until needed (keep public API tight).

## AMB-004 — Internal Execution Group Visibility / Layering

*   Competing principles: Layering violations vs pragmatic workarounds for Bazel
    Python rules.
*   Best-effort call: Flag exposing internal implementation details (such as
    `REQUIRED_EXEC_GROUPS`) as a layering violation.

## AMB-006 — Duplicating Flag Lists in Prose

*   Competing principles: Canonical source linking vs explicit human request in
    the review thread.
*   Best-effort call: Do not override an explicit human request to preserve
    duplicated flag docs.

## AMB-007 — Default Visibility of Newly Imported Third-Party Libraries

*   Competing principles: Public by default for third-party libraries vs
    strictly private until needed.
*   Best-effort call: Private by default (restrict visibility until needed).

## AMB-008 — Excluding BUILD from Copybara Export

*   Competing principles: Standard Bazel export vs external build system
    compatibility (e.g., CMake).
*   Best-effort call: Intentional when exporting to non-Bazel external builds;
    do not flag as an error.

## AMB-009 — Empty `keep-sorted` Blocks

*   Competing principles: Removing no-op comments vs preserving `keep-sorted`
    scaffolding for future additions.
*   Best-effort call: Preserve `keep-sorted` markers even on empty or
    single-entry blocks so future additions stay sorted automatically.

## AMB-011 — Underlying Failure Details in Change Descriptions

*   Competing principles: Brief 1-2 sentence descriptions focusing on high-level
    "why" vs including concrete failure context for bug fixes.
*   Best-effort call: Necessary context; bug-fix descriptions should state what
    failed and why the change fixes it.

## AMB-012 — Unit Test Enforcement for Simple Infrastructure/Glue Scripts

*   Competing principles: Requiring unit tests for new logic vs pragmatic
    handling of simple CI/test glue scripts.
*   Best-effort call: Do not demand unit tests for simple bash/CI glue scripts
    unless complex transformation logic is added.

## AMB-013 — Scope Creep for Downstream Client Migrations

*   Competing principles: Focused change scope vs flexibility on minor scope
    creep.
*   Best-effort call: Warn and suggest splitting unrelated directory migrations
    into a follow-up PR rather than hard-blocking on minor scope creep.

## AMB-014 — Explicit Arguments vs Default Parameter Values

*   Competing principles: Explicit configuration at call sites vs adding default
    arguments to reduce boilerplate.
*   Best-effort call: Prefer explicit passing over adding implicit default
    arguments.

## AMB-015 — Proactive Attribute Forwarding in Wrapper Macros

*   Competing principles: Forwarding `visibility` in wrapper macros vs strict
    API minimalism / YAGNI (using `**kwargs` or waiting for a concrete need).
*   Best-effort call: Wait for a concrete need (YAGNI) or pass `**kwargs`
    rather than manually forwarding individual optional attributes.

## AMB-016 — Speculative Ordering Comments in Build Scripts

*   Competing principles: Requiring comments for non-obvious ordering vs
    avoiding speculative or defensive demands.
*   Best-effort call: Do not demand speculative ordering comments unless there
    is concrete evidence of a bug or subtle invariant.

## AMB-017 — Refactoring External/Unowned Targets

*   Competing principles: Preferring `bool_flag`/`string_flag` over
    `bool_setting` vs keeping changes within scope when the author does not own
    the external targets.
*   Best-effort call: Out of scope; do not ask authors to refactor external or
    unowned targets.
