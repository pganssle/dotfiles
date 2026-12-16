# Voice and Examples: CI/CD & Tooling

## Pattern -> Typical Phrasing

| Pattern | Typical Phrasing |
|---|---|
| Redundant bash invocation | "nit: remove the `bash` part. The shebang..." |
| Config logic leaking | "Instead of hard coding it into the presubmit..." |
| Blocking presubmit rollout | "Change failure status to warning; we're..." |
| Vendored script provenance | "Also put in the comment why we vendor this..." |
| Job/Script naming clarity | "Please rename this to dev_main_postsubmit..." |

## Shell Script Safety & Execution

*   (`.github/workflows/presubmit.yml:64`)
    **Code**: `- run: bash script.sh`
    **Comment**: "nit: remove the `bash` part. The shebang will take care of
    executing bash and is more idiomatic for how to invoke a shell script."

*   (`prebuilt_artifacts.bzl:123`)
    **Code**: `if [ -f "{path}" ]; then`
    **Comment**: "I think this is missing #!/bin/bash"

*   (`commit-msg.sh:4`)
    **Target**: Vendored git hook
    **Comment**: "Also put in the comment why we vendor this: to avoid network
    calls to the remote host, which can be subject to load shedding"

*   (`release_preview.sh:221`)
    **Target**: Environment variable usage for scripts
    **Comment**: "instead of having a COMMIT_MSG_HOOK env variable, just read
    from $CI_SCRIPTS/commit-msg"

## CI Orchestration & Job Configs

*   (`PR-level`)
    **Target**: Script naming
    **Comment**: "Please rename this to dev_main_postsubmit.sh to better
    reflect when/where it runs."

*   (`ci config`)
    **Code**: `failure_status: ERROR`
    **Comment**: "Change failure status to warning; we're not quite ready to
    make it a blocking presubmit yet."

*   (`.github/workflows/presubmit.yml:89`)
    **Target**: CI yaml complexity
    **Comment**: "Instead of hard coding it into the presubmit yaml config, add
    it to the bazelrc as a separate config. Since this is only interested in
    running cpu-compatible tests, call the config 'cpu-tests' or similar (to
    communicate what is being tested). In general, we want the CI config to be
    simple. The more custom settings it has in the particular CI command it
    runs, the easier it is to get into a state of 'it passes in CI but I can't
    reproduce it locally'."

*   (`redact_release.sh:32`)
    **Code**: `echo "Running presubmit script at: ${PRESUBMIT_SCRIPT}"`
    **Comment**: "Move the build/test step after L7 (where redaction/transform
    occurs), and before the steps taken to push."

*   (`.github/workflows/presubmit.yml:62`)
    **Target**: Bazel config matching
    **Comment**: "nit: --config=ci_cpu to match what is used in bazel test"

*   (`.github/workflows/presubmit.yml:62`)
    **Target**: Flag synchronization across steps
    **Comment**: "Please add a comment to note both here and on the test command
    that the flags need to be kept in sync. If they aren't, then cache benefits
    of the build step are lost and the test has to redo that work"

*   (`.github/workflows/presubmit.yml:89`)
    **Target**: Accelerator-specific tags
    **Comment**: "In case it wasn't clear, the `requires-*` tags are special --
    they tell bazel 'this test has a special requirement in order to run'. If a
    test has e.g. `requires-gpu`, it means it must run with accelerator hardware
    available, i.e. it can't run in the cpu-only CI invocation."

## Tooling Integration & Auth

*   (`credentials.cfg:24`)
    **Target**: Credential scope
    **Comment**: "Why is there both an ssh key and PAT? What is the scope of
    access they grant? The name here implies it's to the identity of the bot
    itself. i.e., with this key, I can act as the bot (and get access to
    anything it has), rather than a deploy key that only works with the target
    repo."

*   (`pyproject.toml:24`)
    **Target**: Extraneous URL fragments
    **Comment**: "The `#` portion of a url isn't sent to the server and the shas
    get recorded separately in the resolved requirements anyways"
