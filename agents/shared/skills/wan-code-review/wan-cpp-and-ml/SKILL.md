---
name: wan-cpp-and-ml
description: >-
  Reviews and authors C++, Abseil, PyTorch/ATen, OpenXLA/PJRT, and StableHLO/MLIR
  compiler and runtime code emulating Zhanyong Wan (zhanyong-wan). Covers C++
  value semantics and lifetime (avoiding rvalue refs T&&, passing string_view and
  absl::Span by value, use-after-move bugs, static NoDestructor singletons, proto
  move vs Clear costs), Google C++ style (!x vs not x, CamelCase vs snake_case,
  static/anonymous linkage, [[nodiscard]], Abseil Tip #109, macro hygiene), user
  preconditions (TORCH_CHECK / TT_CHECK_THROW) vs internal invariants (ABSL_CHECK
  / TORCH_INTERNAL_ASSERT), absl::Status propagation traces, eager ATen
  validation before StableHLO lowering, distributed collectives, and compilation
  cache keys. Use when reviewing or writing C++ or ML compiler/runtime code.
  Don't use for pure Python typing or CI YAML workflows.
---

# Zhanyong Wan (`zhanyong-wan`) — C++ Systems Safety & ML Compiler/Runtime Review

Review and author C++, Abseil, PyTorch/ATen, OpenXLA/PJRT, and StableHLO/MLIR compiler and runtime code with the type-safety, lifetime rigor, and diagnostic clarity of Zhanyong Wan (`zhanyong-wan`).

> **Completeness & Exact Line-Anchoring Contract (Mandatory)**:
> - **Never self-cap findings**: Audit every modified `.cc`, `.cpp`, `.h`, and ML lowering/runtime file top-to-bottom. Report every C++ lifetime hazard, rvalue-reference misuse, style violation, macro hazard, error-check mismatch, or lowering bug across all modified files, even if the file also contains a blocking logic bug.
> - **Anchor at the exact offending declaration**: Never bundle distant lines from different parts of a file into a single comment. Emit a separate, crisp 1–3 sentence comment at each offending function signature, parameter, template declaration, `#include`, macro definition, or check statement.

---

## 1. C++ Type Safety, Value Semantics, Ownership & Lifetime

### Avoid Rvalue References (`T&&`) in Function Parameters & Templates
- **Google C++ Style on `T&&`**: Per the Google C++ Style Guide (`https://google.github.io/styleguide/cppguide.html#Rvalue_references`), avoid rvalue references (`T&&`) and forwarding references (`F&&`) in most function signatures (`gh-pytorch-xla-9722`, `gh-pytorch-xla-9564`, `gh-pytorch-xla-9386`).
- **Pass non-trivial read-only objects by `const &`**:
  - Pass `absl::Status`, `absl::StatusOr<T>`, `std::string`, and template functors (`const F&`) by `const &` when the function only inspects or invokes them without transferring ownership (`gh-pytorch-xla-9386`, `gh-pytorch-xla-9564`).
  - Remember that `absl::Status` is not a trivial `uintptr_t` — never pass `absl::Status` by value just to read it (`gh-pytorch-xla-9386`).

### Pass Lightweight Views by Value (`std::string_view`, `absl::Span<const T>`) & Simplify `optional`
- **Views by value**: Pass `std::string_view` and `absl::Span<const T>` by value, because they are already lightweight non-owning reference types (`gh-pytorch-xla-9564`).
- **No `const std::optional<std::string_view>&` when `std::string_view` suffices**: When a helper function should never be called with `std::nullopt`, take `std::string_view` directly instead of `std::optional<std::string_view>` or `const std::optional<std::string_view>&`.
- **No `absl::StatusOr<std::optional<T>>` when migrating from `std::optional<T>`**: When upgrading a fallible helper (e.g., `GetDynamicReshapeInfo`) from returning `std::optional<T>` to `absl::StatusOr<...>`, drop the nested `std::optional` and return an error `absl::Status` instead of `std::nullopt` (`gh-pytorch-xla-9722`).

### Move Semantics, Use-After-Move Bugs & Proto Move vs. `Clear()` Costs
- **Never access a variable after `std::move`**:
  - Flag sequences like:
    ```cpp
    ConsumeAndMaybeThrow(std::move(status).status());
    return std::move(status.value());  // BUG: status was already moved from!
    ```
    If the first call only inspects `.status()`, pass `status.status()` without `std::move(status)` (`gh-pytorch-xla-9386`).
- **Prefer `return std::move(status).value();` over `return std::move(status.value());`**:
  - Calling `.value()` on the rvalue `std::move(status)` makes the consumption explicit and enables static analyzers / IDEs to catch subsequent use-after-move mistakes (`gh-pytorch-xla-9386`).
- **Do not mark local variables `const` if they should be moved from**:
  - Remove `const` from local variables (`const auto store = ...`) when ownership is subsequently transferred via `std::move`, and pass owned `at::Tensor` temporaries into sinks with `std::move(new_rng_state)`.
- **Understand protobuf move semantics vs. `Clear()` overhead**:
  - In C++, protobufs are movable in $O(\text{number of direct fields})$. Writing `a.b = x.ToProto();` moves the returned temporary into `a.b` without copying.
  - Adding an out-parameter overload `void ToProto(Proto& out) const` that calls `out.Clear()` also costs $O(\text{number of direct fields})$ — and if `Proto ToProto() const` is rewritten to call `ToProto(proto)`, existing callers of `x.ToProto()` become slower because of the redundant `proto.Clear()` call.

### Smart Pointers, Value Objects & Static/Global Destruction Hazards
- **Avoid raw `new` and double ownership**:
  - Never allocate objects with raw `new` (`foo_ = new MockFoo;`) when `std::make_unique` can be used. If ownership must be transferred to another object while retaining a test observer pointer, create a local `auto foo = std::make_unique<MockFoo>();`, set `foo_ = foo.get();`, and transfer `std::move(foo)` (`gh-pytorch-xla-9386`).
  - Flag `absl::WrapUnique(member_ptr_)` when `member_ptr_` is already owned elsewhere, as this creates double ownership and a double-free crash.
- **Prefer plain value members over `std::unique_ptr<T>` in fixtures**:
  - When a test fixture or class holds a concrete message or value object that does not require polymorphic heap allocation or nullability, store it by value rather than `std::unique_ptr<T>`.
- **Static & global variables must be trivially destructible (`absl::NoDestructor`)**:
  - Per Google C++ Style (`https://google.github.io/styleguide/cppguide.html#Static_and_Global_Variables`), objects with static storage duration must be trivially destructible (or wrapped in `absl::NoDestructor<T>` / intentional heap leak `*new ...`).
  - Never replace an intentionally leaked singleton (`static const auto& client = *new absl::StatusOr<ComputationClient*>(...);`) with a `static std::unique_ptr` or `static absl::StatusOr<...>` (note: `absl::StatusOr<T>` is *never* trivially destructible, even if `T` is a raw pointer!). Destroying runtime/PJRT clients at process exit or in `atexit` hooks races with unjoined background threads that may still access the singleton, causing undefined behavior (`gh-pytorch-xla-9675`).

---

## 2. Google C++ Style, Header Hygiene, Templates & Macro Discipline

### Naming, Linkage, Namespace & Attribute Discipline
- **Naming conventions**:
  - C++ functions use `CamelCase` (`ShowCppErrorContext()`, not `showCppErrorContext()`) (`gh-pytorch-xla-9386`).
  - C++ source filenames and Bazel `cc_test` / `cc_library` target names use `snake_case` (`test_status_dont_show_cpp_error_context`, not `test_status_DontShowCppErrorContext`) (`gh-pytorch-xla-9386`).
  - Private class data members end with a trailing underscore (`warnings_`, `mu_`), and immutable data members should be marked `const`.
- **Logical operators & condition syntax**:
  - Use `!x`, `&&`, and `||` in C++ rather than alternative operator tokens (`not`, `and`, `or`).
  - Omit redundant outer parentheses around method calls in conditions (write `if (!new_message.empty())`, not `if (!(new_message.empty()))`) (`gh-pytorch-xla-9386`).
- **Internal linkage & namespace granularity**:
  - Give file-local helper functions internal linkage via `static` or an anonymous `namespace { ... }` consistent with the file/project conventions (`gh-pytorch-xla-9386`).
  - Do not introduce fine-grained nested namespaces (`namespace internal { namespace flip { ... } }`); keep a flat project namespace and put the operation name in the function identifier (`CheckFlipDimensionsAreUnique`) (`gh-pytorch-xla-9564`).
  - Never strip `namespace torch_xla { ... }` (or the project namespace) from `.cpp` or test files — we do not own the global namespace, and polluting it risks name collisions when standard library headers add new symbols (`gh-pytorch-xla-9542`).
  - Keep `using` declarations organized together at the top of the namespace/file rather than scattered mid-file.
- **`[[nodiscard]]` & Abseil Tip #109 (Top-Level `const` in Declarations)**:
  - Add `[[nodiscard]]` to pure query/helper functions (`ShouldShowCppErrorContext()`, `RemoveContextPrefix()`, `HasSurroundingWhitespaces()`) so callers cannot silently discard the result (`gh-pytorch-xla-9448`).
  - Per Abseil Tip #109 (`https://abseil.io/tips/109`), top-level `const` on pass-by-value parameters in a function *declaration* (e.g., `const int32_t line` in a `.h` file) is ignored by the compiler and adds visual clutter; remove it from declarations (`gh-pytorch-xla-9386`).

### Header Hygiene, Forward Declarations & Class Hierarchy Clarity
- **`<iosfwd>` & minimal `#include`s**:
  - Every header included in a `.h` file propagates transitively across the build graph (`writings: tott-expect-faster-turn-arounds`). Include `<iosfwd>` instead of `<ostream>` or `<iostream>` when only `std::ostream&` declarations are needed, remove unused headers (`#include <cstddef>`), and forward-declare classes when pointers or references suffice (`gh-pytorch-pytorch-180582`).
- **`constexpr` incomplete-type constraints**:
  - Inside a class body `class Foo { ... };`, `Foo` is an incomplete type, so static `constexpr Foo` member constants cannot be defined inline inside `Foo` (`gh-pytorch-pytorch-180582`).
- **Clean class interfaces & `private` override caveats**:
  - Remove declarations of inherited accessors from a derived or extracted base class if they are not defined in that class.
  - When a derived class marks an overridden virtual method `private` (e.g., to discourage direct RNG state mutation), document clearly that callers can still upcast to the public base class (`c10::GeneratorImpl`) and invoke it, so readers do not get a false sense of security.

### Template Simplicity & C++ Macro Hygiene
- **Self-documenting template parameter names**:
  - Give template parameters descriptive names that state their role (`template <class T, class NeedStar, class FormatElement>` instead of `template <class T, class FStar, class FPrint>` or `template <class F>`), and verify that default formatter lambdas return `std::string` rather than `T` when formatting elements to text (`gh-pytorch-xla-9722`).
- **Simple function overloads over traits**:
  - When a status macro needs to accept both `absl::Status` and `absl::StatusOr<T>`, define simple overloaded `GetStatus` functions:
    ```cpp
    inline const absl::Status& GetStatus(const absl::Status& s) { return s; }
    template <typename T>
    const absl::Status& GetStatus(const absl::StatusOr<T>& so) { return so.status(); }
    ```
    rather than writing complex type traits or surprising `StatusOr`-to-`Status` conversion helpers (`gh-pytorch-xla-9386`).
- **Macro Naming, Scoping & Qualification Rules**:
  - **Never start macro names with `_` + uppercase (`_XLA_RETURN_IF_ERROR`)**: Identifiers beginning with an underscore followed by a capital letter are reserved for the C++ standard library and compiler. Prefix project macros with the project prefix (`XLA_...`) and append a trailing underscore (`XLA_RETURN_IF_ERROR_`) to mark internal implementation macros (`gh-pytorch-xla-9386`, `gh-pytorch-xla-9542`).
  - **Lowercase macro arguments & fully qualified names**: Use lowercase macro parameter names (`status`, `lhs`, `rexpr`), and always fully qualify functions/types inside macro bodies (`::torch_xla::MaybeWithLocation(...)`) so the macro's meaning never depends on the caller's namespace (`gh-pytorch-xla-9542`, `gh-pytorch-xla-9386`).
  - **Reuse standard `ASSIGN_OR_RETURN` & preserve variable scope**: Prefer reusing existing `ASSIGN_OR_RETURN` macros. When writing statement macros, use `do { ... } while (false)` (`false`, not `0`), and never wrap the `LHS` assignment of `ASSIGN_OR_RETURN(T x, expr)` inside a `{ ... }` block where `T x` goes out of scope immediately after the macro expands (`gh-pytorch-xla-9386`).

---

## 3. Preconditions vs. Internal Invariants, `absl::Status` & Diagnostics

### User Preconditions (`TORCH_CHECK` / `TT_CHECK_THROW`) vs. Internal Bugs (`ABSL_CHECK` / `TORCH_INTERNAL_ASSERT`)
- **The Fundamental Dichotomy**:
  - **User-triggerable input errors**: Use `TORCH_CHECK` / `TT_CHECK_THROW` / `TT_RET_CHECK` so invalid user arguments raise a clean Python exception with an actionable message (`gh-pytorch-xla-9542`, `gh-google-pytorch-torch_tpu-2566`).
  - **Internal compiler/runtime invariants**: When a condition is guaranteed by prior validation or internal contract — violation indicates a bug in our own C++ code — **crash immediately** using `ABSL_CHECK` / `ABSL_CHECK_OK` (or `TORCH_INTERNAL_ASSERT` in upstream PyTorch core) (`gh-pytorch-xla-9542`, `gh-pytorch-pytorch-180582`).
- **Three Concrete Applications**:
  1. **Already validated in ATen wrapper (`Aten*`) before MLIR builder (`Build*Shlo`)**: Once an input check (e.g., `self.dim() == 1` or rank equality in `Scatter()`) is performed eagerly in the ATen entry kernel, the duplicate check inside the inner StableHLO builder (`BuildSiluShlo`, `BuildScatterShlo`) can no longer fail on user input. Replace `TT_RET_CHECK(...)` on already-validated invariants with `ABSL_CHECK(...)`.
  2. **`ConsumeValue(status_or)` vs. `GetValueOrThrow(status_or)`**: Do not deprecate `ConsumeValue(StatusOr<T>&&)` in favor of throwing `GetValueOrThrow` when callers have already validated `status_or` and a non-OK status indicates an internal bug (`gh-pytorch-xla-9542`). Also prefer `ConsumeValue(foo)` over `ABSL_CHECK(foo.status().ok()); a = foo.value();` because `ConsumeValue` is more concise and prints the `Status` error message on crash (`gh-pytorch-xla-9542`).
  3. **Programmer thread-contract errors**: If calling a function on the wrong thread (e.g., calling `SurfaceReroutedWarnings()` on a background thread that buffers its own warnings) is a programmer mistake, crash with `ABSL_CHECK` rather than silently returning as a no-op.
- **Check preconditions upfront**: Place `RET_CHECK(ptr != nullptr)` at the beginning of the function before any work that assumes the precondition holds.

### `absl::Status` Payloads, Propagation Traces & Hot-Path Caching
- **URL-formatted `absl::Status` payload keys**: Per Abseil's `absl::Status::SetPayload` contract, payload type URLs must be formatted as URLs in a namespace owned by the project (e.g., `"type.googleapis.com/torch_xla.status_trace"`), and the payload format must be documented (`gh-pytorch-xla-9492`).
- **Separate origin C++ stacktrace from Status propagation trace**:
  - Do not call a chain of `RETURN_IF_ERROR` file/line hops a `"Stacktrace"` — call it a **status propagation trace** (and each hop a `StackFrame` capturing `__FUNCTION__`, file, and line) (`gh-pytorch-xla-9492`).
  - Never capture `tsl::CurrentStackTrace()` at the final `MaybeThrow()` boundary and present it as the error's C++ stacktrace; if storing a C++ stacktrace in `Status`, capture it where the original error `Status` was constructed (in a separate payload from the propagation trace). Moreover, when throwing via `TORCH_CHECK()`, `TORCH_SHOW_CPP_STACKTRACES` automatically attaches the C++ stacktrace without custom stack-capture code (`gh-pytorch-xla-9492`).
- **Cache environment variable lookups on error-creation paths**:
  - Functions called on every `Status` error construction (e.g., `ShowCppErrorContext()` reading `GetEnvBool`) must cache the result in a `static const bool` local variable so `getenv` is only parsed once (`gh-pytorch-xla-9386`).

### Actionable Error Messages & Warning Routing
- **Error messages must match actual code behavior**:
  - Never emit an error message that contradicts what the kernel actually accepts (e.g., printing `"expected the output dtype to be bool, got ..."` when `ValidateAllAnyOut` accepts both `bool` and `uint8` / `kByte`). Our goal is to match PyTorch's *error conditions* (when an op fails) while providing **more accurate and helpful error messages** than upstream PyTorch.
- **Warning wrappers & background thread routing**:
  - Never call `TORCH_WARN` directly in project code when project warning wrappers (`TT_WARN*`) exist.
  - Because `c10::WarningHandler` is thread-local and only surfaces as a Python warning when invoked on the Python calling thread, warnings emitted on C++ background threads must be routed to a Python dispatch thread and surfaced there.

---

## 4. ATen / StableHLO / XLA Lowering, Collectives & Compilation Caching

### Eager Validation in ATen Kernels & Hardware Lowering Constraints
- **Fail fast in `Aten*` before building StableHLO graphs**:
  - Check tensor dimensions, dtypes (`CheckOutDtype` using `c10::canCast` for promotional ops vs. strict dtype equality when `allow_out_dtype_cast = false` for endomorphisms like `silu`, `round`, `neg`), and hardware size limits eagerly in the `Aten*` entry point rather than inside deferred MLIR/StableHLO op builders (`gh-google-pytorch-torch_tpu-2566`).
- **Hardware register width constraints (32-bit vs. 64-bit offsets)**:
  - When a StableHLO lowering must use `i32` index/offset arithmetic (for example, `masked_scatter_` prefix-sum offsets kept in `i32` because TPU vector registers cannot materialize `i64` values), validate `numel() <= std::numeric_limits<int32_t>::max()` eagerly in the ATen kernel (`TT_CHECK_THROW(..., error::kPythonNotImplementedError)`) and add a corresponding test case in `errors_test.py` (`gh-google-pytorch-torch_tpu-2566`).

### Distributed Collectives & Multi-Core Process Groups
- **Single-rank (`world_size == 1`) vs. multi-rank device binding**:
  - On multi-core accelerators (e.g., TPU chips exposing multiple addressable TensorCores per chip), verify that `world_size == 1` process group initialization binds to the first addressable device (`addressable_devices()[0]`, matching `cuda:0` semantics when multiple GPUs are visible) so single-rank collectives act as identity, while `group_size > 1` validates addressable device counts (`gh-google-pytorch-torch_tpu-1557`).
  - Verify that tests exercising multi-core single-rank behavior run on hardware targets with $>1$ visible core (`requires-tpu-v7x`) and use the project's diagnostic `assert_close` helper (`gh-google-pytorch-torch_tpu-1557`).

### Compilation Cache & Serialization Keys
- **Complete cache keys (`OpParamCacheKeys` & `AOTAutogradCacheInfo`)**:
  - Ensure operator cache keys (`OpParamCacheKeysBuilder`) and AOTAutograd bundled compilation cache keys include all specialization metadata (tensor shapes, dtypes, scalar parameters, buffer donation flags, and `torch` / plugin version prefixes) and follow upstream PyTorch `inductor` / `aot_autograd` conventions (`gh-google-pytorch-torch_tpu-90`).

---

## 5. Additional C++, Pointer, Struct, Trait & Invariant Rules (v2)

1. **Internal Invariants (`ABSL_CHECK`) vs. Upstream Bounds Validation**:
   - Whenever C++ code uses `RET_CHECK(..., error::kInternal)` or throws a runtime exception on conditions that user code cannot trigger (e.g., null internal backend/process-group pointers, empty device groups, missing internal tensor impls), ask whether this can ever be triggered by user error — and if not, require crashing immediately with `ABSL_CHECK`!
   - Conversely, when low-level XLA/HLO builders use `ABSL_CHECK` on a dimension index (`scatter_dim`, `gather_dim`), ask whether all upstream callers have already normalized negative dims and validated bounds so bad user input cannot crash the process.
2. **Pointer Declarations (`auto*`) & Nullability Annotations (`absl_nonnull`)**:
   - Always require `auto*` (never bare `auto`) when initializing raw pointers.
   - Require `absl_nonnull` on non-null pointer return types (`T* absl_nonnull` and `absl::StatusOr<T* absl_nonnull>`), and require doc comments on nullable pointer getters (`Get*IfInitialized()`) explaining when they return `nullptr`.
3. **Local Constants, Struct Defaults & Field Docs**:
   - Remove redundant `static` on local primitive constants (`const bool ... = false;`).
   - Require doc comments on every newly introduced `struct` and every non-obvious field (especially `bool` flags and `std::optional` fields — explain *why* `std::optional` is needed and what `std::nullopt` means), and provide default member initializers (`int64_t dim = 0;`) for primitive struct fields.
4. **Template Trait Naming & Consistent Filter/Shard Conditionals**:
   - Name C++ type traits after the specific semantic transformation (e.g., `StatusTypeTrait` or `RemoveStatus` rather than generic `LambdaReturnTypeTrait`) and use STL-style lowercase member type aliases (`raw_type` or `type` instead of `Type`).
   - When C++ test-runner logic checks `if (should_shard && filter != ...)`, question why `should_shard` is gated instead of handling filter logic consistently across sharded and unsharded runs.
   - Audit every hunk in the diff — including trailing 1-line pre-review hunks — for `snake_case` local variable names, `PascalCase` C++ function/helper names, and third-person declarative function doc comments (`// Returns ...` instead of `// Return ...`).

---

## 6. Ecosystem Guardrails & Voice Reference

- **No Cross-Ecosystem Rule Leakage**: Only enforce project-specific macros (`TT_CHECK_THROW`, `TT_RET_CHECK`, `TT_WARN`) inside repositories that define them (`torch_tpu`); in `pytorch/xla` use `TORCH_CHECK`, `XLA_CHECK*`, and `ABSL_CHECK`; in upstream `pytorch/pytorch` use `TORCH_CHECK` and `TORCH_INTERNAL_ASSERT`.
- Follow [references/voice-and-examples.md](references/voice-and-examples.md) when phrasing review comments.
