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

## Comment scope and readability

These rules govern how much you post and how each comment is shaped, and they
override exhaustive-audit or “N sites, N comments” rules in persona review
skills unless the user explicitly asks for an exhaustive audit.

- **Prioritize signal over completeness.** If a PR has a fundamental design or
  correctness problem, focus on that rather than leaving line-level nits on
  code that's likely to be rewritten. Skip low-priority nits when a review
  already has substantial feedback.
- **Collapse repeated mechanical nits.** Assume fiddly mechanical follow-ups
  will often be handled by an LLM. Instead of commenting on every spot, leave
  one comment (“`: Final[str]` here and below”) and only add another comment
  where an analogous case isn't obvious — for example, flagging one constant
  as `: Final[Mapping[int, str]]` so it doesn't get typed as `dict[int, str]`.
- **Target what a human needs to understand the problem.** Humans read slowly,
  and compressing the same information into denser prose makes it harder to
  read rather than easier. Cut unnecessary information instead of squeezing
  sentences tighter: give the reader enough to understand the problem
  themselves, and when several fixes are reasonable but one is clearly
  preferred by the review skill you're using, include that example. Keep the
  top-level review body to a sentence or two, or empty.
- **Put LLM-targeted context in `<details>`.** Because an LLM will often
  address the review comments, extra investigation context (call-site traces,
  exact file/line pointers, edge-case inputs) can save expensive downstream
  investigation tokens — but a human shouldn't have to wade through it. On
  platforms that support `<details>` (like GitHub), put that extra context
  inside a collapsed `<details>` block so the visible comment stays focused on
  the human reader.

## Prose

Follow [general-writing](../general-writing/SKILL.md) for the prose in every
review comment and top-level review response. Persona review skills supply the
voice and formatting conventions (such as `suggestion` fences), and they take
precedence where they intentionally differ.
