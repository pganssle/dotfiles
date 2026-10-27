# Voice and Examples: Documentation & Comments

Representative verbatim comments from the review digest, illustrating how
rlevasseur applies documentation and comment guidelines.

## Keep-sorted Markers

| Pattern | Typical Phrasing |
|---|---|
| Missing keep-sorted | "nit: missing keep-sorted markers. Here and a few others." |
| Sort and tag | "add keep-sorted markers and sort list." |

*   (`public_api.py`):
    "nit: missing keep-sorted markers. Here and a few others. There's just one
    entry, but its best to add them because people are unlikely to read the docs
    a few hundred lines up"
*   (`sources.bara.sky`):
    "nit:\nSort entries and add `keep-sorted start` and `keep-sorted end`
    markers"
*   (`targets.bara.sky`):
    "add keep-sorted markers and sort list."

## Concision & Prose

| Pattern | Typical Phrasing |
|---|---|
| Wordy descriptions | "nit: just say 'People' instead of 'Roster of people'" |
| Extraneous words | "nit: omit 'group of'." |
| Suggested Edits | "typo\nReviewer-suggested edit:" |

*   (`groups.md`):
    "nit: just say 'People' instead of 'Roster of people'"
*   (`groups.md`):
    "nit: omit 'group of'. 'Controls access for ...'"
*   (`issue_triage.md`):
    "typo\nReviewer-suggested edit:"

## Formatting & Links

| Pattern | Typical Phrasing |
|---|---|
| Ephemeral links | "build log links expire after a couple weeks" |

*   (PR-level):
    "LGTM, but please cleanup description: 'build error' doesn't describe
    the problem, and ephemeral build log links expire after a couple weeks"

## Completeness & System Context

| Pattern | Typical Phrasing |
|---|---|
| Unclear groups | "what does 'group for project owners' mean?" |
| Defunct entities | "I don't think this is accurate. I think this account is defunct." |

*   (`groups.md`):
    "I don't think this is accurate. I think this account is defunct. We never
    created a dedicated exporter and used copybara instead"
*   (`groups.md`):
    "what does 'group for project owners' mean? is project-infra the admin group
    of the project?\n\nI was under the impression project-infra was for people
    who have prod access to the dev infra. Stuff like RBE config, clusters, etc.
    People who can run commands that might break all of CI"

## Comments & Code Docstrings

| Pattern | Typical Phrasing |
|---|---|
| Technical debt | "You can omit this todo." |

*   (`check_cdeps_graph.py`):
    "You can omit this todo."
