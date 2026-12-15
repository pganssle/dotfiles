---
name: code-review
description: >-
  Baseline delivery, attribution and prose rules for posting or drafting code
  review comments (PRs, CLs, diffs). Use for any code review, alongside
  persona- or domain-specific review skills when one applies.
---

# Code review

Follow these baseline rules whenever you draft or post code review comments.
Persona- and domain-specific review skills supply what to look for and the
reviewer's voice, while the rules below govern how comments are delivered and
written.

## Posting and attribution

- **Prefer draft comments.** Whenever the review platform or tool supports
  draft or pending review comments (such as a pending GitHub PR review or
  Gerrit/Critique drafts), leave comments as drafts rather than publishing
  them directly so the user can review and submit them.
- **Mark AI comments with `🤖`.** Unless you know for certain that the review
  system already marks AI-generated comments explicitly, end every comment
  with `🤖` on its own line:

  ```markdown
  Should this check `idx < 0` as well?

  🤖
  ```

  If you aren't sure whether the platform marks AI comments, include the `🤖`
  line. This attribution line overrides `general-writing`'s rule against
  emojis.

## Prose

Follow [general-writing](../general-writing/SKILL.md) for the prose in every
review comment and top-level review response. Persona review skills supply the
voice and formatting conventions (such as `suggestion` fences), and they take
precedence where they intentionally differ.
