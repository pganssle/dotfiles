# code-review-rlevasseur

A code-review persona suite distilled from Richard Levasseur's (`rlevasseur`)
review history and engineering rules using the `swarm-cloner` methodology. The
skill spawns concurrent domain sub-agents, each with its own self-contained
prompt file:

*   [`review-process-pr-description-prompt.md`][proc]
*   [`review-code-style-prompt.md`](./review-code-style-prompt.md)
*   [`review-bazel-starlark-prompt.md`](./review-bazel-starlark-prompt.md)
*   [`review-python-prompt.md`](./review-python-prompt.md)
*   [`review-shell-prompt.md`](./review-shell-prompt.md)
*   [`review-ci-cd-tooling-prompt.md`](./review-ci-cd-tooling-prompt.md)
*   [`review-copybara-prompt.md`](./review-copybara-prompt.md)
*   [`review-docs-prompt.md`](./review-docs-prompt.md)
*   [`review-sql-prompt.md`](./review-sql-prompt.md)
*   [`review-justification-auditor-prompt.md`][just]
*   [`review-report-format.md`](./review-report-format.md)

[proc]: ./review-process-pr-description-prompt.md
[just]: ./review-justification-auditor-prompt.md

## Maintenance

*   `references/ambiguous_for_user.md` lists best-effort boundary calls
    (AMB-001 to AMB-017) for subtle trade-offs across domains.
*   Field-test calibration: when the clone reviews a live change that
    `rlevasseur` also reviews, diff kept, deleted, and added comments and encode
    the generalizable deltas.
