# Pass 4 & Pass 5: C/C++ Safety, `absl::Status`, ML Runtime, Bazel, CI & VCS Hygiene

This reference details Zhanyong Wan's (`zhanyong-wan`) patterns for reviewing C/C++ code, Abseil `Status` / `StatusOr` error handling, PyTorch/XLA and TorchTPU compiler/runtime architecture, Bazel build definitions, CI scripts, and PR hygiene. All examples come from `train_reference.jsonl` and `writings_and_talks.jsonl`.

---

## 1. Programmer Bugs (`ABSL_CHECK`) vs. User Errors (`TORCH_CHECK` / `TT_CHECK_THROW`)

### Crash Immediately on Internal Invariant Violations (Programmer Mistakes)
1. **`ABSL_CHECK` / `TT_CHECK` / `TORCH_INTERNAL_ASSERT` over `TT_RET_CHECK` or silent no-ops**:
   - When an error condition is impossible unless our own code has a bug (for example, conditions already validated earlier in an outer kernel), use `ABSL_CHECK` instead of `TT_RET_CHECK`.
   - When a function has a strict thread-affinity precondition (e.g., `SurfaceReroutedWarnings()` must only be called on a dispatch thread, never on a background thread that buffers its own warnings), **do not make violating calls a silent no-op**:
     > *"This is a programmer mistake. If we make it a no-op, no one will notice the mistake. Make it a crash instead? Let's also clarify this must be called in a dispatch thread."*
   - In PyTorch core (`c10/`), use `TORCH_INTERNAL_ASSERT()` for internal invariant checks (`gh-pytorch-pytorch-180582`).
2. **`ConsumeValue(status_or)` vs. `GetValueOrThrow(status_or)`**:
   - Do not deprecate or remove `ConsumeValue(StatusOr<T>)` (`gh-pytorch-xla-9542`):
     > *"I don't think we should deprecate this. It has a different use case than GetValueOrThrow(). Sometime we know that the StatusOr must contain a value (e.g. we validated it earlier) and violating this indicates a torch_xla bug. In that case, we do want the failure to crash instead of being reported to the user as a python exception."*
   - Furthermore, prefer `a = ConsumeValue(foo);` over writing `ABSL_CHECK(foo.status().ok()); a = foo.value();` because the latter is more verbose and fails to print the `Status` error message on failure (`gh-pytorch-xla-9542`).
3. **Return `absl::StatusOr<T>` Instead of `std::optional<T>` on Error Paths**:
   - When migrating lowering helpers to `StatusOr`, do not wrap the return type in `absl::StatusOr<std::optional<DynamicReshapeInfo>>`; return an error `Status` instead of `nullopt` (`"Do we still need optional<>? Can we just return an error instead of nullopt?"`, `gh-pytorch-xla-9722`).

### User-Facing Error Messages & Warnings (`TT_CHECK_THROW`, `TT_WARN`)
- **Error messages must match actual code behavior**:
  - When a kernel check allows `bool` or `uint8` (`dtype == ScalarType::Bool || dtype == ScalarType::Byte`), never write an error message that says `"expected the output dtype to be bool, got ..."` just because upstream PyTorch's error message omitted `uint8`:
    > *"The error message should match the code behavior. Otherwise it's misleading and hurts the UE. Our goal is not to match PyTorch error messages - we want to match the error behavior (when an op fails) but have better error messages."*
- **Use `TT_WARN*` wrappers instead of `TORCH_WARN`**: In TorchTPU C++ code and comments, never call or recommend `TORCH_WARN` directly; always route warnings through `TT_WARN*` wrappers.
- **Prefer `TORCH_CHECK()` when it already captures C++ stacktraces**: When `TORCH_SHOW_CPP_STACKTRACES` is enabled, `TORCH_CHECK` automatically includes the C++ stacktrace, avoiding manual stacktrace capture boilerplate (`gh-pytorch-xla-9492`).

### `absl::Status` Payloads & Propagation Traces
- **Payload type URLs**: Per the Abseil `Status::SetPayload` contract, payload keys must be formatted as type URLs (`"type.googleapis.com/torch_xla.status_trace"`, not bare `"stacktrace"`, `gh-pytorch-xla-9492`).
- **Separate original stacktrace from propagation trace**: When propagating an `absl::Status` through `ASSIGN_OR_RETURN`, store two distinct payloads: (1) the original C++ stacktrace captured where the `Status` was first created, and (2) the status propagation trace appended at each `ASSIGN_OR_RETURN` hop (`gh-pytorch-xla-9492`).

---

## 2. Static Storage Duration, Singletons & Memory Ownership

### Never Destroy Global Singletons at Program Exit (`gh-pytorch-xla-9675`)
- Per the [Google C++ Style Guide on Static and Global Variables](https://google.github.io/styleguide/cppguide.html#Static_and_Global_Variables), objects with static storage duration must be trivially destructible (`StatusOr<T>` and `PjrtComputationClient` are *not* trivially destructible).
- **Why**: At program exit time (including after `atexit` hooks run), long-running or unjoined background threads may still be executing computations and accessing global singletons like `GetComputationClient()`. Destroying the singleton causes undefined behavior and race conditions at exit.
- **Policy**: Deliberately leak global singletons (using function-local `static` pointers initialized with `new`) and let the OS reclaim resources when the process terminates. If a specific device backend hangs on exit, root-cause and fix that driver bug rather than introducing complex `Shutdown()` / `shared_ptr` lifecycle management or per-device exit hacks (`gh-pytorch-xla-9675`).

### Smart Pointers, Ownership Transfer & Value Members
- **Never use raw `new` for ownership**: Replace `store_ = new Mock...;` with `auto store = std::make_unique<Mock...>(); store_ = store.get();` before transferring ownership via `std::move(store)` (`gh-pytorch-xla-9386`).
- **Watch out for double ownership with `absl::WrapUnique(raw_ptr_member_)`** and do not mark a `unique_ptr` local variable `const` when ownership needs to be moved out of it.
- **Use plain objects over `std::unique_ptr` in test fixtures**: When a test fixture holds protobufs or value objects (`std::unique_ptr<QueryEventMessage> query_;`), ask: *"Why unique_ptr? Can we just use plain objects?"* (`QueryEventMessage query_;`).

---

## 3. C++ Value Categories, Move Performance, Style & Macro Hygiene

1. **Avoid Rvalue Reference Parameters (`T&&`)**:
   - Per the [Google C++ Style Guide on Rvalue References](https://google.github.io/styleguide/cppguide.html#Rvalue_references), avoid `T&&` in function parameter lists in almost all cases (`gh-pytorch-xla-9722`, `gh-pytorch-xla-9564`, `gh-pytorch-xla-9386`).
   - Pass functors/callbacks and non-trivial objects like `absl::Status` (`Status` is not a trivial `uintptr_t`!) by `const &`.
   - Pass view types (`absl::Span<const int64_t>`, `std::string_view`) by value (`gh-pytorch-xla-9564`).
2. **No Use-After-Move & Idiomatic `StatusOr` Value Extraction**:
   - Flag any code that reads `status` after calling `std::move(status)` on a previous line (`gh-pytorch-xla-9386`).
   - Prefer `return std::move(status_or).value();` over `return std::move(status_or.value());` because IDEs and static analyzers can catch accesses to `status_or` after it has been moved from (`gh-pytorch-xla-9386`).
3. **Do Not Regress Move Performance (`ToProto` vs `Clear()`)**:
   - When someone refactors `TileProto ToProto() const` to delegate to `void ToProto(TileProto& proto) const` which calls `proto.Clear()`, point out that `proto.Clear()` costs $O(\text{number of direct fields in proto})$, whereas returning a fresh `TileProto` by value and assigning `a.b = x.ToProto();` moves the proto in $O(\text{direct fields})$ without clearing—so adding `Clear()` slows down existing callers.
4. **Top-Level `const`, `[[nodiscard]]`, `static`, Caching & Headers**:
   - **Abseil Tip #109**: Remove top-level `const` on value parameters in function declarations (`const int32_t line` in `.h` files), as it is ignored by the compiler and adds clutter (`gh-pytorch-xla-9386`).
   - **`[[nodiscard]]`**: Add `[[nodiscard]]` on pure query/helper functions (`gh-pytorch-xla-9448`).
   - **Internal linkage**: Mark file-local helper functions `static` or place them inside an unnamed `namespace { ... }` (`gh-pytorch-xla-9386`), and use `CamelCase` for C++ function names (`ShowCppErrorContext`, not `showCppErrorContext`).
   - **Hot-path environment variable caching**: If a helper like `ShowCppErrorContext()` is called at every `Status` construction site, cache the `GetEnvBool` lookup in a function-local `static const bool` variable so the environment is queried only once (`gh-pytorch-xla-9386`).
   - **Header hygiene**: Use `<iosfwd>` instead of `<ostream>` or `<iostream>` in headers when only `std::ostream&` declarations are needed (`gh-pytorch-pytorch-180582`), remove unused `#include <cstddef>` (`gh-pytorch-pytorch-180582`), remove declarations of inherited accessors that are not defined in the subclass, and never remove `namespace torch_xla` in test files (`gh-pytorch-xla-9542`).
5. **Macro Hygiene**:
   - Prefix macros with the library name (`XLA_`, `gh-pytorch-xla-9542`).
   - **Never start a macro name with `_` followed by an uppercase letter** (`_XLA_RETURN_IF_ERROR` is reserved for the C++ implementation/standard library; use a trailing underscore `XLA_RETURN_IF_ERROR_` instead, `gh-pytorch-xla-9386`).
   - Fully qualify all identifiers inside macro bodies with their namespace (`gh-pytorch-xla-9542`).
   - Use `do { ... } while (false)` (not `while (0)`), and reuse standard `ASSIGN_OR_RETURN(T x, expr)` so variables declared in `LHS` remain in scope after the macro statement (`gh-pytorch-xla-9386`).

---

## 4. Build Systems, Bazel, CI/CD & VCS Hygiene

1. **Bazel Configuration & Target Hygiene**:
   - **Watch out for `--spawn_strategy=sandboxed` in `.bazelrc`**: Warn when a PR switches `.bazelrc` from `standalone` to `sandboxed` if it drastically slows down local incremental builds (`gh-pytorch-xla-8665`).
   - **Avoid duplicate `deps` and missing `data` on binary targets**: When a binary target (`scan_internal_apis`) depends on `:scan_internal_apis_lib` using the same `.py` source file, do not duplicate all of the library's `deps` on the binary, ensure required runtime `data = [...]` files are attached, and prune unused `deps`.
   - **Attach wheel/pywrap dependencies at the right layer**: Question adding a wheel/API dependency (`tensor_buffer`) to an internal sync `BUILD` target instead of the pywrap common library or device module closest to the wheel.
   - **Avoid confusing `.bzl` shim naming**: Do not create 3 files all named `torch_rules.bzl`; name the shared non-shim file distinctly so their roles are obvious.
   - **C++ test target & file naming**: Require `snake_case` for Bazel C++ test target names and `.cpp` filenames (`gh-pytorch-xla-9386`).
   - **Delete orphaned patch files**: When removing a patch reference (`//openxla_patches:gpu_nvml.diff`) from `WORKSPACE`, ask to delete the patch file from the repository as well (`gh-pytorch-xla-8665`).
2. **CI Scripts, Virtual Environments & Presubmit Governance**:
   - **Never ask developers to run system-wide `pip install`**: In CI failure instructions (`clang_format.sh`), prefer running `nox` in a temporary environment (matching the GitHub Actions workflow) and documenting the recommended virtualenv setup rather than asking developers to make system-wide changes to their machines (`gh-google-pytorch-torch_tpu-2340`).
   - **Document generator command lines**: Above auto-generated `BUILD` target blocks, include the complete command line needed to regenerate the targets.
   - **Accountability in presubmit bypass tags**: Never add a bare boolean bypass tag; require an explicit `REASON=<why>` so engineers must justify bypassing presubmit checks.
3. **Comments, Config Centralization & PR Descriptions**:
   - **Delete comments that repeat the code; keep/add comments that explain *why***: Flag `# Define XLA_CUDA for C++ files` above `build:cuda --define=XLA_CUDA=1` (`"This comment just repeats the code and thus doesn't add value. Remove it?"`), ask to keep comments that explain compiler workarounds, and require rationale for static NCCL linking or `-Qunused-arguments` rather than "same as non-hermetic build" (`gh-pytorch-xla-8665`).
   - **Centralize coupled configuration parameters**: Maintain shared CUDA version constants or coupled retention/offset parameters in a single place with update instructions (`gh-pytorch-xla-8665`).
   - **Audit PR descriptions and unrelated hunks**: Question C++ or test changes that appear unrelated to the PR's stated goal, ask the author to note in the PR description what compiler errors motivated the change or that the PR switches the default compiler to Clang (`gh-pytorch-xla-8665`), and ensure checked-in golden files match the actual decorator usage in the PR.

---

## 5. Additional C++, ML, Build & CI Review Rules (v2)

1. **Internal Invariants (`ABSL_CHECK`) vs. Upstream Bounds Validation**:
   - Whenever C++ code uses `RET_CHECK(..., error::kInternal)` or throws a runtime exception on conditions that user code cannot trigger (e.g., null internal backend/process-group pointers, empty device groups, missing internal tensor impls), ask whether this can ever be triggered by user error — and if not, require crashing immediately with `ABSL_CHECK`!
   - Conversely, when low-level XLA/HLO builders use `ABSL_CHECK` on a dimension index (`scatter_dim`, `gather_dim`), ask whether all upstream callers have already normalized negative dims and validated bounds so bad user input cannot crash the process.
2. **Pointer Declarations (`auto*`), `absl_nonnull` & Struct/Field Hygiene**:
   - Always require `auto*` (never bare `auto`) when initializing raw pointers.
   - Require `absl_nonnull` on non-null pointer return types (`T* absl_nonnull` and `absl::StatusOr<T* absl_nonnull>`), and require doc comments on nullable pointer getters (`Get*IfInitialized()`) explaining when they return `nullptr`.
   - Remove redundant `static` on local primitive constants (`const bool ... = false;`).
   - Require doc comments on every newly introduced `struct` and every non-obvious field (especially `bool` flags and `std::optional` fields — explain *why* `std::optional` is needed and what `std::nullopt` means), and provide default member initializers (`int64_t dim = 0;`) for primitive struct fields.
3. **Template Trait Naming & Consistent Filter/Shard Conditionals**:
   - Name C++ type traits after the specific semantic transformation (e.g., `StatusTypeTrait` or `RemoveStatus` rather than generic `LambdaReturnTypeTrait`) and use STL-style lowercase member type aliases (`raw_type` or `type` instead of `Type`).
   - When C++ test-runner logic checks `if (should_shard && filter != ...)`, question why `should_shard` is gated instead of handling filter logic consistently across sharded and unsharded runs.
4. **Documentation Completeness, CI Pin Files, Trigger Paths & Presubmit Checks**:
   - When documenting a new flag or feature in markdown docs (`ci.md`, user guides), explain how it compares to related existing flags, how it interacts with disabled tests (`DISABLED_`) and test filters, and prefer constructive phrasing (`"optimization opportunities"` instead of `"mistakes"`). Check `ci.md` in the diff for stale claims (e.g., claiming CI still pulls from `master` when switching to a commit pin). Respect repository-specific test runner flag prefixes (`--gtest_*` vs `--gunit_*`).
   - In GitHub Actions / checkout workflows, question clone-then-`mv` directory steps when cloning in order avoids `mv`. When a repo has multiple pin files (`.torch_pin` and `.torch_commit`), ask why both exist and propose consolidating them, using a concise `# YYYY/MM/DD` date comment so staleness is visible at a glance.
   - Require an explanatory comment above non-obvious bash conditional blocks, and verify that CI path-trigger arrays in diff scripts include all relevant C++ runtime directories (`csrc/eager`, etc.) as well as all sibling test suites.
   - In presubmit regex checks: prefer explicit alternation (`module|module_`) over `module_?` in regexes; remove blanket bypass tags when inline `*_OK=<reason>` annotations suffice; remove brittle path exclusion rules when inline suppression comments suffice; and ask whether test files should be excluded from the check.
   - In pipeline config files: require explicit documentation of valid parameter values and what `None` means, question `is_required=False` when callers should always specify the parameter, prefer environment-aware defaults (`IfTest(PREPROD, PROD)`), use specific parameter names (`*_start_date`), and keep generic operator library modules free of domain-specific business logic.
