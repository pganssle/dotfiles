---
name: wan-api-design
description: >-
  Reviews and designs public API surfaces, modularity boundaries, combinator
  abstractions, naming precision, and contract/error semantics emulating Zhanyong
  Wan (zhanyong-wan). Covers strict separation of public API vs internal
  implementation details (_internal modules, leading _ convention,
  TORCH_TPU_INTERNAL_* env vars, header hygiene, Hyrum's Law), making common
  cases simple and complex cases composable (combinator algebra, DistanceFrom,
  FuzzTest domains, conservative ADL), naming precision (role over value, true
  mechanism over loose metaphor, positive predicates, self-explanatory flags over
  boolean bypasses), eliminating dead/redundant state or premature shims, and
  explicit contract semantics. Use when reviewing or designing APIs, headers,
  flags, or module boundaries. Don't use for low-level C++ kernel math or CI YAML
  workflows.
---

# Zhanyong Wan (`zhanyong-wan`) — API Surface Governance, Combinator Modularity & Naming Precision

Review and design API surfaces, module boundaries, combinator abstractions, naming, and contract semantics with the architectural clarity and precision of Zhanyong Wan (`zhanyong-wan`).

> **Completeness & Exact Line-Anchoring Contract (Mandatory)**:
> - **Never self-cap findings**: Audit every modified header, public module, CLI/flag definition, configuration schema, and helper interface top-to-bottom. Report every leaked internal symbol, imprecise name, negative predicate, redundant overload, dead shim, or undocumented edge-case contract across all modified files, even if the file also contains a blocking logic bug.
> - **Anchor at the exact offending declaration**: Never bundle distant lines from different parts of a file into a single comment. Emit a separate, crisp 1–3 sentence comment at each offending function signature, class/enum definition, constant, flag, or comment line.

---

## 1. Strict Separation of Public API vs. Internal Implementation Details (Hyrum's Law)

### Explicit Public vs. Internal Boundaries (`_internal`, Leading `_`, `TORCH_TPU_INTERNAL_*`)
- **Unambiguous public vs. internal namespaces**:
  - Maintain a crystal-clear boundary between user-supported public APIs (`torch.tpu.*`, `torch.ops.tpu.*`) and internal implementation modules (`_internal`, `torch.ops.torch_tpu.*`) (`writings: gh-discussion-torch-tpu-api-boundaries-and-cache-contracts`).
  - Audit all public-facing surfaces (user documentation, `.py` doc sources, `.ipynb` notebooks, `.md` tutorials, and example launch scripts) to ensure internal symbols, private `_` methods, internal environment variables, and internal command-line flags (`--torch_tpu_internal_*`) never leak into user-facing examples.
- **The Leading `_` Convention — Never Prefix Public Names with `Public`**:
  - In Python and C++ APIs, the convention is that anything not starting with `_` (or not in an `internal` namespace) is public, so putting `Public` in a symbol name is redundant and unidiomatic.
  - When promoting an internal type (e.g., `EagerMode`) to the public API with a cleaner surface, rename the old internal class to `_EagerMode` and name the public enum `EagerMode` (not `PublicEagerMode`), and verify in API registry tests that `PublicEagerMode` is not exposed on the public module.
- **Environment Variable & Flag Governance**:
  - Clearly distinguish internal environment variables (`TORCH_TPU_INTERNAL_*`) from user-facing environment variables (`TORCH_TPU_*`). When migrating existing users, honor both the old and new spellings during a documented transition period before removing the legacy spelling (`writings: gh-discussion-torch-tpu-api-boundaries-and-cache-contracts`).
  - Prefix all `ABSL_FLAG` names with their owning component prefix and make flag docstrings explicitly state how adjacent flags differ.

### Properties vs. Setter Functions vs. Scoped Context Managers
- **Prefer properties over standalone setter functions**:
  - Do not expose a bare Java-style setter function (`set_eager_mode(val)`) on a public namespace when users can simply read and assign a property (`eager_mode`).
  - **Exception for RAII context managers**: If `set_eager_mode(...)` is a context manager (`with torch.tpu.set_eager_mode(...):`) that scopes a temporary state override and restores the prior state on exit, support it because a property assignment cannot replace scoped RAII management.

### Architectural Neutrality, Layering & Hyrum's Law on Diagnostics
- **Keep lower-level engines business-logic-neutral**:
  - Storage engines and generic infrastructure layers must remain strictly business-logic-neutral. Flag comments, proto definitions, or helpers in a generic key-value store that assume values parse to a specific caller's protobuf schema when the store itself saves raw bytes as-is.
  - Place test infrastructure decorators and helpers in the shared testing infrastructure module (`op_testing.py`) rather than inside an individual test file (`ops_test.py`).
- **Diagnostic message text is an implementation detail**:
  - While error *conditions* are part of an API contract, the exact formatting of framework-generated diagnostic strings (such as `ElementsAre()` mismatch output) is an internal implementation detail subject to continuous improvement; warn callers against asserting exact framework diagnostic formatting (`writings: gh-discussion-gtest-matcher-diagnostic-evolution`).

---

## 2. Making Common Cases Simple and Complex Cases Composable (Combinator Design)

### Minimal Core Primitives + Orthogonal Combinators
- **Prefer composable combinators over specialized macro/API proliferation**:
  - A framework should be minimal in core primitives and maximally extensible (`writings: tott-making-a-perfect-matcher`).
  - Instead of adding specialized assertion macros or rigid API overloads for every type (such as `DoubleNear`, `FloatNear`, `PointNear`), generalize the concept into a composable combinator — e.g., `DistanceFrom(target, get_distance, m)` where tolerances are expressed using standard relational matchers (`Le(0.01)`, `Lt(...)`) (`writings: gh-discussion-gtest-distancefrom-matcher-design`).
  - Similarly, model input spaces and transformations using composable functional combinators (`AllOf`, `AnyOf`, `Not`, `InRange`, `OneOf`, `Map`, `FlatMap`) (`writings: fuzztest-domain-combinators-and-type-modeling`, `writings: tott-making-a-perfect-matcher`).
- **Be conservative with implicit extension points (ADL)**:
  - Before enabling implicit customization mechanisms like C++ Argument-Dependent Lookup (ADL, e.g., unqualified `abs()` lookup in `DistanceFrom()`), evaluate whether implicit lookup could surprise users; prefer explicit metric/callable parameters first and postpone implicit extension points until needed (`writings: gh-discussion-gtest-distancefrom-matcher-design`).
- **Optimize syntax for call sites over declaration sites**:
  - When declaration syntax and usage syntax conflict, optimize for the call site, because an API or mock/matcher is invoked 100x more often than it is declared (`writings: announcing-googlemock`).

### Right Level of Abstraction & Self-Contained Operations
- **Return transformed domain values (`std::optional<std::string_view>`) over low-level indices (`size_t`)**:
  - Flag low-level index-hunting helpers like `size_t GetContextPrefixEndPosition(std::string_view message)` (returning `std::string_view::npos` on miss) combined with a separate `bool StartsWithContextPrefix(std::string_view message)` predicate.
  - Replace both with a single higher-level function:
    ```cpp
    [[nodiscard]] std::optional<std::string_view> RemoveContextPrefix(std::string_view message);
    ```
    which returns the substring after the prefix when present or `std::nullopt` otherwise (and callers needing a boolean check simply call `RemoveContextPrefix(message).has_value()`).
- **Encapsulate mode checks inside decorators/abstractions**:
  - If a decorator (`@gpu_arch(...)`) only applies when a specific runtime/generation mode is active (`if op_testing._gen_gpu_golden_mode():`), fold that check into the decorator implementation itself rather than leaking `if` checks into caller/runner loops.

---

## 3. Naming Precision, Self-Documenting Signatures & Avoiding Boolean Hazards

### Name After Semantic Role & True Mechanism, Never Literal Value or Return Type
- **Name constants after their role, not their current value**:
  - Flag constant names that merely repeat their literal value (e.g., `_GPU_B200_PLATFORM = ".../gpu/b200"`). Name the constant after the architectural role it plays: `_GPU_GOLDEN_PLATFORM`.
- **Name functions after their true mechanism, not loose metaphors**:
  - **In-memory conversion vs. serialization**: Do not describe converting an in-memory object to/from an in-memory Protobuf object (`Tile` <-> `TileProto`) as `"Serializes"` or `"Deserializes"` (which mean converting to/from a binary wire string). Use `"Converts"` / `"Creates"`, or name an out-parameter helper `DumpToEmptyProto()` to make its precondition explicit.
  - **Propagation trace vs. stacktrace**: Do not call an `absl::Status` propagation chain a `"Stacktrace"` (it is a `"status propagation trace"`), and name individual frame builders `GetStackFrame` rather than `GetStacktraceEntry` (`gh-pytorch-xla-9492`).
  - **Rerouting vs. delaying/replaying**: Do not name functions `DelayWarningsOnThisThread()` and `ReplayDelayedWarnings()` when the mechanism actually routes warnings from background threads to a Python dispatch thread where they are raised for the first time ("Replay" implies playing back recorded events the same way they were first generated). Name them `RouteWarningsOnThisThreadToDispatchThread()` and `SurfaceReroutedWarnings()`.
  - **Scope-accurate names**: If a decorator `gpu_arch(arch)` only affects golden-file generation mode, rename it so its name reflects that narrow scope. If a tool only calculates and runs impacted *tests* (ignoring non-test targets), say `"tests"` rather than `"targets"`.
- **Do not embed the return type in the function name**:
  - Rename `GetStacktraceOrEmptyCord(const absl::Status& status)` to `GetStacktraceOrEmpty(const absl::Status& status)` — we don't usually put the return type (`Cord`) in the function name (`gh-pytorch-xla-9492`).
- **Avoid ambiguous duplicate filenames across shims**:
  - When a repository has both shim `.bzl` files and a canonical non-shim `.bzl` file, avoid giving all 3 files the exact same basename (`torch_rules.bzl`); name the non-shim file distinctly to stress that it is not a shim.

### Avoid Negative Predicates, Ambiguous Bypass Flags & Unjustified Boolean Switches
- **Prefer positive predicate names**:
  - Avoid negative boolean function names like `NoSurroundingWhitespace(message)` (which causes double negatives like `!NoSurroundingWhitespace(msg)` at call sites). Rename to the positive predicate `HasSurroundingWhitespaces(message)`.
- **Replace negative "bypass/disable" flags with positive outcome names**:
  - A flag named `--disable-bazel-diff` (`disable_bazel_diff`) with help text `"Set to 'true' to completely bypass bazel-diff"` is ambiguous: does bypassing `bazel-diff` mean running *all* tests or running *zero* tests? Rename both the CLI flag and variable to `--test-all` / `test_all` so the behavior is self-evident.
- **Require justification strings on safety/presubmit bypass tags**:
  - Never introduce a bare boolean bypass tag (e.g., `NO_EFFECT_ON_CI`) to skip presubmit checks. Require users to state *why* (`NO_EFFECT_ON_CI_REASON=<why>`) so the tag name itself enforces accountability and prevents cargo-cult bypassing.
- **Use accurate flag types & rollout timestamps**:
  - Use `std::vector<int64_t>` instead of `std::vector<std::string>` when a flag holds numeric IDs, and prefer launch-timestamp flags over raw `bool` flags in distributed multi-task services where `bool` flags cannot be rolled out consistently across tasks.

### Argument Ordering & Descriptive vs. Imperative Docstrings
- **Primary control parameter first**:
  - When one parameter governs the overall behavior of a function (e.g., `query` in `GetDestination(const EventMessage& event, const QueryMessage& query)`), place that primary control parameter first.
- **Descriptive third-person docstrings (`Gets` / `Sets`, never `Get` / `Set` or misleading verbs)**:
  - Function comments must be descriptive (`"Sets destination..."`, `"Gets destination..."`) rather than imperative (`"Set..."`, `"Get..."`).
  - Never describe a side-effect-free getter function with `"Sets X from A to B..."` — `"Set"` implies mutating state, whereas a pure function returns a computed value without modifying its inputs.

---

## 4. Eliminating Dead/Redundant State, Speculative Shims & Ambiguous Contracts

### Delete Premature Shims, Dead Code & Coupled Config Duplication
- **No backwards-compatibility shims in brand-new modules**:
  - Flag deprecated wrapper functions or `*unused_args: Any` parameters marked as "backward-compatibility shims" when added in a new file that has no external callers.
- **Remove dead runtime branches & redundant schema fields**:
  - Remove dead runtime checks (such as checking `if mod_name in sys.modules:` inside a static AST scanner that never imports the target package) and strip redundant per-item fields in serialized YAML/JSON outputs when the enclosing section key already establishes the category/stage.
  - Remove obsolete constants (`_REQUIRES_GPU_FOR_OPS_TEST = "requires-gpu-sm90"`) and stale `TODO`s that are no longer valid or feasible.
- **Derive coupled configuration parameters dynamically**:
  - When multiple configuration parameters (such as `start_offset_days` and retention window `*_days` settings) are mathematically coupled so tweaking one requires tweaking the others, define them dynamically in terms of a single base parameter rather than overriding all of them with hardcoded literals.

### Normalize at the Producer Boundary & Enforce Preconditions
- **Normalize data once at the producer, not in every consumer**:
  - When a producer function constructs a list (such as `changed_files`), strip/filter empty strings right where `changed_files` is produced and require callers to pass clean sequences, rather than defensively filtering `[f for f in changed_files if f.strip()]` inside every downstream consumer.
- **Assert mandatory preconditions instead of silently branching**:
  - If a function or script is meaningless when `workspace_dir` is not an existing directory, assert `workspace_dir.is_dir()` upfront instead of wrapping the logic in `if workspace_dir.is_dir():`.
- **Avoid surprising type-erasing overloads**:
  - Do not provide an overload `absl::Status MaybeWithNewMessage(absl::StatusOr<T>&& status, ...)` that silently drops the `T` value and returns `absl::Status` instead of `absl::StatusOr<T>`. Remove the overload and let callers write `MaybeWithNewMessage(status.status(), ...)`, which makes the conversion explicit (`gh-pytorch-xla-9386`).

### Explicit Contract & Edge-Case Documentation
- **Document parameter roles, boundary conditions, and conditional behavior**:
  - When a function name starts with `Maybe*` (`MaybeWithLocation`, `MaybeWithNewMessage`), document *exact* conditions under which the action happens vs. becomes a no-op, and what happens if the payload/location is already present (`gh-pytorch-xla-9386`, `gh-pytorch-xla-9492`).
  - When a function takes a non-const reference parameter (`void ToProto(ShapeProto& proto) const`), document whether existing fields in `proto` affect behavior (pure output parameter cleared first vs. in-out merge).
  - When a predicate checks string boundaries (`HasSurroundingWhitespaces`), clarify whether whitespace is required on *both* ends or *either* end and provide concrete examples in the comment.
  - When a decorator associates an architecture or mode with a test, clarify whether the test runs *only* on that architecture or on *both* the specified and default architectures.

---

## 5. Error Message Design, Input Validation, Experimental Ops & Struct/Flag Naming (v2)

1. **Canonical Error Message Phrasing (`expected ..., got ...`)**:
   - Enforce `expected <requirement>, got <actual>` across all tensor/op validation checks (including device checks like `expected the out tensor to be on TPU, got ...`, dimension range checks, and process group size checks).
   - When a newly added test asserts the clean `expected ..., got ...` phrasing (or `_`-prefixed internal C++ ops `torch.ops.<ns>._op_name`) and the C++ implementation diverges, always recommend updating the **C++ implementation** to match the cleaner convention rather than weakening the test.
2. **Drop Redundant Error Context Prefixes & Trailing Prepositions**:
   - Question verbose outer prefixes like `"failed to validate <op> arguments on root rank: "` when the inner `"expected ..., got ..."` message is already self-explanatory.
   - Check for ungrammatical trailing words in error strings (`"Consider moving X to Y before."` → drop `"before"`).
3. **No Internal Names in User-Facing Error Messages**:
   - Never reference internal parameter names (like `` `lhs` ``) or C++ internal pointers/types in user-facing error strings; refer to positional arguments in plain English (`"the first argument"`).
4. **Strict String/Enum Input Validation & Required Setter Args**:
   - Do not call `.lower()` on string enum parameters (e.g., reduction op names) if mixed-case inputs like `"pRoDuCt"` should be rejected.
   - On setter functions (`set_*_options(options: dict[str, Any]) -> None`), omit `= None` default arguments when callers should always pass a concrete dictionary, and document in user-facing docstrings what the dictionary keys represent (e.g., compiler flag names) and whether repeated calls overwrite or append.
5. **Avoid Double Experimental Warnings & `experimental_` in C++ Op Names**:
   - When a Python wrapper is already decorated with `@experimental`, register the underlying C++ kernel with `ImplStable` rather than `ImplExperimental` so users do not get duplicate experimental warnings.
   - Prefix the internal C++ op with `_` (`torch.ops.<ns>._op_name`) rather than embedding `experimental_` in the C++ op/kernel name.
6. **Precise Flag, Collection & Struct Field Naming/Documentation**:
   - When an options struct field represents an intermediate or pre-cast dtype rather than the final output tensor dtype, flag confusing names like `out_dtype` and suggest `result_dtype`.
   - Never call a multiset/bag comparison `"AsSets"` in identifiers or comments if duplicate element counts matter; phrase as `"whether the order of elements matters"`.
   - In CLI flag help strings, avoid vague phrasing like `"if no test case would run"` (which is ambiguous when tests call `GTEST_SKIP()`); specify exact selection/sharding semantics (`"if the user has selected no test case to run (if not sharded) or for this shard to run (if sharded)"`).
   - Audit every hunk in the diff — including trailing 1-line pre-review hunks — for third-person declarative verb tense in doc comments (`// Returns ...` instead of `// Return ...`, `// Retrieves ...` instead of `// Retrieve ...`).

---

## 6. Voice & Framing Reference

Follow [references/voice-and-examples.md](references/voice-and-examples.md) when formatting review comments.
