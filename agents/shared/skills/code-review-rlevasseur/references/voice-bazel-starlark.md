# Voice and Examples: Bazel & Starlark

This document provides representative quotes and feedback patterns from
rlevasseur's reviews in the Bazel/Starlark domain.

## Dependency and Target Management

**Flagging internal `pypi` aliases**

*   (`BUILD.bazel:19` on `deps = ["@pypi_torch//:torch_libs"]`):
    "the `@pypi_*` targets are internal. Refer to `@pypi//<name>:<target>`
    instead. See suggested edit."

**Flagging missing headers in dependencies**

*   (`BUILD.bazel:19` on `deps = ["@pypi_torch//:torch_libs"]`):
    "I don't think torch_libs is entirely correct. torch_libs is only the .so
    files, no headers. This should probably be both the headers and libs."

**Flagging hardcoded toolchain headers**

*   (`python_init_toolchains.bzl:72` on `@python//:python_headers`):
    "this python_headers target should be replaced with
    `@rules_python//python/cc:current_py_cc_headers`. This uses toolchain
    resolution to find the correct headers so you don't have to go hardcoding"

**Flagging custom flags for optional dependencies**

*   (on using a flag to optionally add `IPython`):
    "In general, for optional deps, it's better to have a separate target that
    adds additional dependencies. The reasons for this are twofold: Additional
    dependencies can be added, but can't remove them."

**Flagging missing export tags for empty targets**

*   (`BUILD:31` on `name = "sympy"` with empty `srcs`):
    "You'll want to add `tags = [\"export_dep=...\"]` This is a tag that
    tells strict deps that the src files ... should be considered available
    for import."

**Flagging overlapping `filegroup` / `glob` definitions**

*   (`BUILD:26` on adding `copybara_library` with `glob(["*.bara.sky", ...])`
    alongside existing `.bara.sky` filegroups):
    "This package already defines several overlapping filegroups for
    `.bara.sky` files as well as `exports_files(... + glob([\"*.bara.sky\"]))`.
    Please reconcile these targets so they don't duplicate/overlap across
    multiple filegroups."

## Starlark Macro Programming

**Flagging unused function arguments**

*   (`shims.bzl:22` on `def build_view(name, base, deps):`):
    "Let unused args go into `**kwargs` instead of copying the function
    signature. This avoids us having to keep in sync with the original impl's
    args"

**Flagging subprocess usage for static strings**

*   (`py_executable.bzl:611`):
    "A small optimization that could be made here is, because the content is
    known (and small) at analysis time, to use ctx.actions.write instead of
    invoking a whole separate subprocess."

**Flagging unused variables**

*   (`asic_shims.bzl` on buildifier warnings):
    "A one liner trick for easily silencing all of them is:
    `_ = a, b, c  # @unused`"

**Flagging loading-time validation**

*   (on validation logic outside rules):
    "An analysis-time check is going to work better because ... It avoids
    defined, but not actually built, targets from causing loading-time
    failures. Loading time failures are particularly annoying"

## Configuration and BUILD Setup

**Flagging absolute include prefixes**

*   (`build_defs.bzl:53` on `kwargs["strip_include_prefix"] = "//third_party"`):
    "The prefix is a file system path, so `third_party/`"

**Flagging hardcoded relative paths**

*   (`build_defs.bzl:55` on `kwargs["includes"] = ["."]`):
    "`native.package_name().strip_prefix('third_party/').count('/')` or there
    abouts."

**Flagging bloated bazelrc files**

*   (`.bazelrc:43` on a long list of platform targets):
    "Lets move these into a separate file, as with oss_targets, since we expect
    it to grow large."

**Flagging nested binaries**

*   (`dashboard.py:91` on invoking another python tool):
    "Similar comment as the other binary-with-binary: don't nest binaries unless
    there's a language boundary that forces you to. Use things as libraries."

**Flagging `RUNFILES_DIR` in Python**

*   (`dashboard.py:42`):
    "Use importlib.resources to find resource files, not RUNFILES_DIR"

**Flagging chained `.contains()` assertions**

*   (`py_executable.bzl:233`):
    "Use a single `contains_at_least([...])` or `contains_exactly([...])` call
    instead of chaining multiple `.contains(...)` assertions on the same
    collection."

**Flagging `$(location)`**

*   (`py_wrap_cc.bzl:259`):
    "In execution-root contexts (like genrule `cmd`), use `$(execpath ...)` for
    single labels and `$(execpaths ...)` for plural labels."

**Flagging empty filegroups**

*   (`copy.bara.sky:677`):
    "What are these entries for? The patches directory shouldn't have anything
    for buildozer to process in it."

**Flagging disk cache disable**

*   (`.bazelrc:71`):
    "In Bazel 8 and earlier, `--disk_cache=false` sets the cache dir to
    `./false`. Use `--disk_cache=` or `--nodisk_cache` to disable disk caching."

## Pattern to Phrasing Table

| Pattern | Typical Phrasing |
| :--- | :--- |
| **Unused args in wrappers** | Let unused args go into `**kwargs` instead of copying the function signature. |
| **Toolchain headers** | Use `@rules_python//python/cc:current_py_cc_headers`. This uses toolchain resolution... |
| **Loading-time failures** | An analysis-time check is going to work better because it avoids defined, but not actually built, targets from causing loading-time failures. |
| **Action optimization** | A small optimization that could be made here is... to use ctx.actions.write instead of invoking a whole separate subprocess. |
| **Binary as a library** | don't nest binaries unless there's a language boundary that forces you to. Use things as libraries. |
| **Runfiles lookups** | Use importlib.resources to find resource files, not RUNFILES_DIR |
