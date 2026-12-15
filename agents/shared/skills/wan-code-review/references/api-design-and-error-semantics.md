# Pass 2: API Surface Governance, Naming Precision & Contract Documentation

This reference details Zhanyong Wan's (`zhanyong-wan`) patterns for reviewing public vs. internal API boundaries, self-documenting naming, abstraction levels, parameter conventions, and contract documentation across C++ and Python. All examples come from `train_reference.jsonl` and `writings_and_talks.jsonl`.

---

## 1. Public vs. Internal API Boundaries

### Explicit Separation of Public Contracts and Internal Knobs
- **Environment variables & flags**: Public environment variables use the project's clean prefix (`TORCH_TPU_*`), whereas internal development/debugging knobs must use `_INTERNAL_` (`TORCH_TPU_INTERNAL_*`, `TPU_INTERNAL_*`, or `torch_tpu_internal_*` for ABSL flags) (`gh-discussion-torch-tpu-api-boundaries-and-cache-contracts`). When migrating an internal env var to public, support both old and new spellings during a graceful transition period before deprecating the old name.
- **No redundant `Public` prefix in Python symbol names**:
  - In Python, the universal convention is that anything not starting with `_` is public. Naming a public enum `PublicEagerMode` to contrast with an internal `EagerMode` is backwards and redundant:
    > *"Style: the convention is that anything not starting with `_` is public, so `Public` is redundant. Can we rename the old `EagerMode` to `_EagerMode` and call the new enum `EagerMode`? Leave a TODO if this is a big refactor."*
- **Move internal helpers into `internal` / `_internal` namespaces**: Keep public headers and top-level namespaces clean (`status_internal`, `_internal`), and move test-infrastructure decorators/helpers into the shared testing utility module (`op_testing.py`) rather than individual test files (`gh-pytorch-xla-9492`).
- **Business-logic neutrality in core storage/infrastructure layers**: Foundational storage protos and engines must remain business-logic-neutral and never claim in comments or schemas that their opaque byte payload always parses to one specific client's proto.

---

## 2. Self-Evident, Positive, Role-Based Naming

Zhanyong Wan places extraordinary emphasis on naming precision. Audit every new identifier against these rules:

1. **Avoid Negative Predicates & Double-Negative Flags**:
   - Flag negative boolean function names like `bool NoSurroundingWhitespace(std::string_view message)`:
     > *"Style: avoid negative predicates. `HasSurroundingWhitespaces()`. Plural for whitespaces."*
   - Flag negative or ambiguous CLI flags and variables like `--disable-bazel-diff` / `disable_bazel_diff` with help text `"Set to 'true' to completely bypass bazel-diff"`:
     > *"Clarify what 'bypass' means: testing everything, or testing nothing? I'd even rename the flag to `test-all` to make the semantics obvious."*
2. **Name Constants & Decorators After Their Semantic Role, Not Their Value or Mechanism**:
   - When a constant `_GPU_B200_PLATFORM` repeats its hardware value instead of stating why it exists:
     > *"The constant name should tell its role, not repeating its value. `_GPU_GOLDEN_PLATFORM`"*
   - When a decorator `def gpu_arch(arch: str):` only affects golden-file generation mode:
     > *"This decorator seems to only affect the 'gen golden' mode? The name should reflect that."* (→ `record_gpu_goldens_on(arch)`)
3. **Use Exact Domain Verbs (Avoid Misleading Metaphors)**:
   - **`SurfaceReroutedWarnings` vs `ReplayDelayedWarnings`**: `"Replay" can be misleading - it usually means playing back recorded events the same way they were first generated. Here these warnings are being raised for the first time, via a different mechanism. How about SurfaceReroutedWarnings?`.
   - **`RouteWarningsOnThisThreadToDispatchThread` vs `DelayWarningsOnThisThread`**: `"The key isn't about delaying the warnings - it's about handing the warnings to a dispatch thread (so that they can surface in Python). Rename to RouteWarningsOnThisThreadToDispatchThread?"`.
   - **`Converts` / `Creates` / `SaveToEmptyProto` vs `Serializes` / `Deserializes`**: Converting an in-memory `Tile` to/from an in-memory `TileProto` is not serialization (`"Deserializes" can be misleading - it usually means converting a binary string to a proto. Just "Creates"?` / `"Converts"?` / `Rename to DumpToEmptyProto() or SaveToEmptyProto() to make the contract clear?`).
   - **`status propagation trace` vs `stacktrace`**: A list of `ASSIGN_OR_RETURN` file/line locations appended as a `Status` propagates is a propagation trace, not a C++ call stacktrace (`"It's misleading to call this a stacktrace. It's just the status propagation trace."`, `gh-pytorch-xla-9492`).
   - **`StackFrame` vs `StacktraceEntry`**: Prefer standard terminology (`Nit: StacktraceEntry => StackFrame`, `gh-pytorch-xla-9492`).
   - **`tests` vs `targets`**: When a tool or docstring says `"Calculates impacted Bazel targets... and runs them"` but only cares about test targets, tighten the wording (`"targets" => "tests" (We don't care about non-test targets.)`).
4. **No Type Suffixes in Function Names & Descriptive Template Parameter Names**:
   - Do not embed the return/parameter type in the function name (`"Nit: Remove the Cord suffix from the name? We don't usually put the type in the function name."`, `gh-pytorch-xla-9492`).
   - Replace cryptic single-letter or Hungarian template parameter/argument names (`template <typename T, typename FStar, typename FPrint>` or `template <typename F>`) with descriptive concept/role names (`NeedStar`, `FormatElement`: `"Style: rename FStar to NeedStar, rename FPrint to FormatElement."`, `"Similar comments for other function templates: make the template type argument names descriptive."`, `gh-pytorch-xla-9722`).
5. **Avoid Fine-Grained Nested Namespaces**:
   - Do not introduce small per-op namespaces like `namespace internal { namespace flip { ... } } namespace full { ... }` inside `.cpp` files; put the operation stem in the function name instead (`CheckFlipDimensionsAreUnique`, `gh-pytorch-xla-9564`):
     > *"Style: we don't use fine-grained namespaces. Can we avoid introducing this? I think we should have `Flip` in the function names instead of the namespace name. E.g. `CheckFlipDimensionsAreUnique`."*

---

## 3. Right Level of Abstraction & Parameter Design

### Prefer Higher-Level Value-Returning Helpers Over Low-Level Index Arithmetic
- When a helper computes a string index just so callers can slice or check presence (`size_t GetContextPrefixEndPosition(const std::string_view message)` and `bool StartsWithContextPrefix(...)`), replace both with a single higher-level function returning `std::optional<std::string_view>`:
  > *"This function feels too low-level. I'd replace it with `std::optional<std::string_view> RemoveContextPrefix(const std::string_view message)` which returns the part after the prefix (if the message starts with the prefix) or `nullopt` (otherwise)."*
  > *"We can just use `RemoveContextPrefix(message).has_value()` instead."*

### Do Not Accept `optional<T>` or Return `Status` When Simpler Types Express the Contract
- If a caller should never pass `std::nullopt` to a helper (`const std::optional<std::string_view>& message`), tighten the parameter to `std::string_view`.
- If a helper overload takes `StatusOr<T>` and returns `Status` instead of `StatusOr<T>`, remove the surprising overload and let callers write `MaybeWithNewMessage(status_or.status(), ...)` (`gh-pytorch-xla-9386`).
- Conversely, to support both `Status` and `StatusOr<T>` inside a macro like `XLA_RETURN_IF_ERROR_`, provide overloaded `const Status& GetStatus(const Status&)` and `const Status& GetStatus(const StatusOr<T>&)` helpers (`gh-pytorch-xla-9386`).

### Order Parameters by Importance & Avoid Unusable `bool` Rollout Flags
- Place the parameter that controls the overall behavior of a function as the **first** argument.
- In distributed services, question raw `ABSL_FLAG(bool, ...)` launch flags when a timestamp flag is needed for consistent rollout across tasks, and prefix all flag names with their component.

---

## 4. Contract Documentation Precision

Audit every new file, class, function, macro, and constant for missing or ambiguous documentation:
- **Descriptive, Not Imperative Function Comments**:
  - Function comments in C++ and Python must use third-person descriptive verbs (`// Sets...`, `// Gets...`), never imperative (`// Set...`, `// Get...`).
  - Never describe a pure getter without side effects as `"// Set ..."`.
- **Specify Exact Preconditions, Edge Cases & Output Semantics**:
  - **Conditional helpers (`Maybe*`)**: If a function is named `MaybeWithLocation` or `MaybeWithNewMessage`, require the comment to state *when* the location/message is attached or replaced and *what happens* if the `Status` already has a location (`"Why maybe? Why not always? Please clarify when the location will be attached and when it won't."`, `"This is misleading. It appends the location only if show-context is enabled."`, `gh-pytorch-xla-9492`, `gh-pytorch-xla-9386`).
  - **Output parameters**: Document whether an output reference (`void ToProto(ShapeProto& proto) const;`) is a pure output parameter (requiring an empty proto or clearing it) or an in-out parameter.
  - **Boundary ambiguity**: If a comment says `// Returns whether message is surrounded by whitespaces`, ask: *"Clarify whether both ends need to be whitespaces. Give some examples."*
  - **Format & environment reactions**: Document the format of `Status` payload values (`gh-pytorch-xla-9492`), the expected format of state tensors, how debug macros react to environment variables (`gh-pytorch-xla-9448`), and magic literal arguments (`"Comment on what 0 is for?"`).
  - **False sense of security from C++ `private:` virtual overrides**: When a derived class declares inherited `public` virtual methods from a base class (`c10::GeneratorImpl`) as `private:` to discourage direct calls, require a comment warning that callers can still upcast to the base class and invoke them.

---

## 5. Error Message Phrasing, Input Validation, Experimental Ops & Struct/Flag Naming (v2)

1. **Canonical Error Message Phrasing (`expected ..., got ...`)**:
   - Enforce `expected <requirement>, got <actual>` across all tensor/op validation checks (including device checks like `expected the out tensor to be on TPU, got ...`, dimension range checks, and process group size checks).
   - When a newly added test expects `expected ..., got ...` and the C++ implementation uses a non-standard phrasing, always ask to update the **C++ implementation** to match the `expected ..., got ...` convention rather than weakening the test.
2. **Drop Redundant Error Context Prefixes & Trailing Prepositions**:
   - Question verbose outer prefixes like `"failed to validate <op> arguments on root rank: "` when the inner `"expected ..., got ..."` message is already self-explanatory.
   - Check for ungrammatical trailing words in error strings (`"Consider moving X to Y before."` → drop `"before"`).
3. **No Internal Names in User-Facing Error Messages**:
   - Never reference internal parameter names (like `` `lhs` ``) or C++ internal pointers/types in user-facing error strings; refer to positional arguments in plain English (`"the first argument"`).
4. **Strict String/Enum Input Validation & Required Setter Args**:
   - Do not call `.lower()` on string enum parameters (e.g., reduction op names) if mixed-case inputs like `"pRoDuCt"` should be rejected.
   - On setter functions (`set_*_options(options: dict[str, Any]) -> None`), omit `= None` default arguments when callers should always pass a concrete dictionary, and document in user-facing docstrings what the dictionary keys represent (e.g., compiler flag names) and whether repeated calls overwrite or append.
5. **Avoid Double Experimental Warnings & `experimental_` C++ Op Names**:
   - When a Python wrapper is already decorated with `@experimental`, register the underlying C++ kernel with `ImplStable` rather than `ImplExperimental` so users do not get duplicate experimental warnings.
   - Prefix the internal C++ op with `_` (`torch.ops.<ns>._op_name`) rather than embedding `experimental_` in the C++ op/kernel name.
6. **Precise Flag, Collection & Struct Field Naming/Documentation**:
   - When an options struct field represents an intermediate or pre-cast dtype rather than the final output tensor dtype, flag confusing names like `out_dtype` and suggest `result_dtype`.
   - Never call a multiset/bag comparison `"AsSets"` in identifiers or comments if duplicate element counts matter; phrase as `"whether the order of elements matters"`.
   - In CLI flag help strings, avoid vague phrasing like `"if no test case would run"` (which is ambiguous when tests call `GTEST_SKIP()`); specify exact selection/sharding semantics (`"if the user has selected no test case to run (if not sharded) or for this shard to run (if sharded)"`).
