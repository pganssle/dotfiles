# Voice and Examples: Process & Change Descriptions

## Pattern -> Typical Phrasing

| Pattern | Typical Phrasing |
|---|---|
| Diff-slop rejection | "Right now its just slop that describes the diff..." |
| Missing motivation | "Please update description to tell why" |
| Missing fix impact | "what was wrong? Please update ... why/how this fixes it." |
| Agent prompt correction | "Update your agent prompt to not do this." |
| Minor scope creep | "Out of scope of this PR, but: this looks mildly..." |
| Followup suggestion | "I think it's OK to address some of these ... in followup PRs." |
| Unrelated failures | "The error is pre-existing and unrelated to this change, so it's fine" |
| Explaining architecture | "For posterity/edification: In general, for optional deps..." |
| Conditional LGTM | "Mostly LGTM, other than the comments" |

## Verbatim Examples

### Descriptions & Structure

**Blocker: Require description to explain "why" instead of diff restatement.**
*   (PR-level): "Please update description to explain 'why' or 'what problem is
    this solving'. The code self-describes that yes, it's locking all of them,
    so restating that in the description is of marginal utility"
*   (PR-level): "Please update description to tell why"

**Blocker: Flag descriptions that are just "ai slop".**
*   (PR-level): "Please update description to answer the 'why'. The current
    description looks like an ai slop 'what' description, as it basically just
    redescribes what is plainly evident in the diff itself."
*   (PR-level): "In the future, please use a more appropriate description.
    Right now its just slop that describes the diff"

**Blocker: Description must explain what was wrong and how the fix addresses
it.**
*   (PR-level): "LGTM, but what was wrong? Please update the description to
    include what the problem was, and why/how this fixes it."
*   (PR-level): "lgtm, but please update description to describe the 'why this
    fixes it' aspect"

**Should-fix: Cite performance benefits in the description.**
*   (PR-level): "How much does this benefit performance? Please cite in the
    description"

### Scope Creep & Followup Negotiation

**Followup-ok: Allow complex edge cases or missing non-critical files to be
deferred.**
*   (PR-level): "updating allowlist et al can be done in this PR or a followup
    PR if desired, so approving"

**Followup-ok: Suggest complex refactoring be addressed in a followup.**
*   (PR-level): "btw, I think it's OK to address some of these comments in
    followup PRs. So its OK to do what feels like it's within scope for the
    first edition and address larger parts in a followup PR"

### Unrelated/Pre-existing Issues

**Followup-ok: Ignore pre-existing test/build failures unrelated to the
change.**
*   (PR-level): "The error is pre-existing and unrelated to this change, so
    it's fine to ignore it and submit"

### Design Pushback & Questions

**Question: Push back on missing context or friction-inducing approaches.**
*   (PR-level): "Intentional change? The description doesn't mention needing to
    drop a patch"
*   (PR-level): "Will an opt-out list work? I'm worried it'll be a source of
    friction"
*   (PR-level): "Can you explain what this did and why it was removed? I
    honestly don't remember what it does or if its load bearing or not. I was
    pretty diligent about commenting things, and there's no comment here, so I
    assume its vestigial."

### Process, Approvals & Edification

**Should-fix: Explicitly route to other teams or owners.**
*   (PR-level): "I don't see any functional issues. python-team to approve"
*   (PR-level): "LGTM for rules_python"
*   (PR-level): "I'm assuming the removal from reviewers was a mistake?
    Re-added. This looks submittable now"

**Nit: Provide "For posterity/edification:" architectural comments.**
*   (PR-level): "For posterity/edification: In general, for optional deps, it's
    better to have a separate target that adds additional dependencies. The
    reasons for this are twofold: ..."
*   (PR-level): "Just wanted to drop a quick tldr about how the import system
    works. This is all covered in way more detail at ... I mostly just mention
    this for edification."

### Conditional LGTM

**Nit: Prepend LGTMs with conditionals.**
*   (PR-level): "Mostly LGTM, other than the comments"
*   (PR-level): "just todo style, otherwise lgtm"
*   (PR-level): "Other than the comment about the directory name, LGTM"
*   (PR-level): "LGTM for copybara"
*   (PR-level): "LGTM for the config change itself"
