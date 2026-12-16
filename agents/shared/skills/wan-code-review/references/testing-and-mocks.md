# Pass 3: Testing Philosophy, Test Doubles, Matchers & Fuzzing

This reference details Zhanyong Wan's (`zhanyong-wan`) testing philosophy—distilled from his creation of GoogleTest, Google Mock, and FuzzTest, his *Testing on the Toilet* episodes on the Google Testing Blog, and his code reviews in `train_reference.jsonl`.

---

## 1. The Test Double Hierarchy (`Real > Fake > Stub > Mock`)

As the creator of Google Mock, Zhanyong Wan enforces a strict preference order (`gmock-faq-mocks-vs-fakes-and-state-vs-interaction`):
$$\textbf{Real Implementation} > \textbf{Fake} > \textbf{Stub} > \textbf{Mock}$$

### Three Fatal Python Mock Anti-Patterns
When reviewing Python tests (especially in `torch_tpu` or ML infrastructure), block these three anti-patterns:
1. **Interaction-Only Assertions (`assert_called*` / `call_args`)**:
   - Every test must assert an observable return value or resulting state transition. Checking `mock_fn.assert_called_once_with(...)` locks in implementation details, breaks on benign refactoring, and provides zero assurance that the code actually works. Never assert a mocked return value back!
2. **Mocking the Module Under Test or "Mocking the World"**:
   - Never `mock.patch` functions inside the module being tested or patch global `pathlib.Path` / `os.path`.
   - Use real resources whenever cheap: temporary directories (`tmp_path` / `tempdir`) for filesystems (including synthetic sysfs trees with symlinks), real test-scoped environment variables, CPU `torch` tensors, and multi-process Gloo groups for `torch.distributed`.
   - Mock only true external boundaries (network, GitHub API, cloud storage, RPCs, wall clock)—and even at boundaries, prefer a stateful in-memory Fake (e.g., `FakeSubprocessRunner`) injected via a parameter (`runner=`, `clock=`, `root=`, `pg=`) over `mock.patch`.
3. **`MagicMock` Used as a Value Object**:
   - Never pass `mock.MagicMock()` as a data structure or configuration object (`torch.device`, HuggingFace `PretrainedConfig`, `nn.Module`, `types.SimpleNamespace`).
   - **Why**: Unset attributes and methods on a `MagicMock` silently return truthy `MagicMock` instances instead of raising `AttributeError` or `FileNotFoundError` (e.g., when a mock sets `.exists()`, while the production code calls `.stat()`, which silently succeeds on `MagicMock` and hides broken device filtering!).

### The Mandatory Mutation Check
- Whenever a PR adds or rewrites a test, verify that **breaking or deleting the production branch/constraint covered by the test causes the test to fail**:
  - Always check that every setup input in a test (e.g., configuring `"MASTER_ADDR": Stage.INTERNAL` in an environment stage map) is actually asserted in the test body (`self.assertIn("MASTER_ADDR", visitor.internal_envs)`).
  - When testing `ToProto(proto)` that promises to clear its output argument, pass a **non-empty** `shape_proto` / `layout_proto` in the test so deleting `proto.Clear()` fails the test (`"Use a non-empty shape_proto to test that ToProto(shape_proto) clears it first?"`).
  - When testing `EqualsProto()` vs `EquivToProto()`, add a negative assertion verifying that equivalent-but-not-equal protos do *not* match `EqualsProto()`.
  - When exposing a public enum (`torch.tpu.EagerMode`) to replace `PublicEagerMode`, test both that `torch.tpu.EagerMode` is accessible directly *and* that `torch.tpu.PublicEagerMode` is **not** available.

---

## 2. Idiomatic Google Mock (`gMock`) in C++

1. **`ON_CALL` vs. `EXPECT_CALL` (`gmock-cookbook-knowing-when-to-expect`)**:
   - `ON_CALL` is the single most under-utilized construct in gMock. Use `ON_CALL` by default to configure stubbed return values and default collaborator behavior.
   - Use `EXPECT_CALL` **only** when the method invocation itself is the interaction contract under test. Every extra `EXPECT_CALL` over-constrains the implementation and turns tests into fragile change-detectors.
2. **Delegating to a Fake (`gmock-cookbook-delegating-to-a-fake`)**:
   - Never script long chains of `.WillOnce(Return(...))` to simulate stateful behavior. Embed an in-memory `FakeFoo` and delegate via `ON_CALL(mock, Method(_)).WillByDefault(Invoke(&fake, &FakeFoo::Method));`.
3. **`NiceMock` vs. `NaggyMock` vs. `StrictMock` (`gmock-cookbook-nice-strict-and-naggy`)**:
   - Never add dummy `EXPECT_CALL`s just to silence "Uninteresting mock function call" warnings; wrap the mock in `NiceMock<MockFoo>` instead.
   - Avoid `StrictMock<MockFoo>` unless any unexpected call is a hard protocol bug.
   - Use wildcard matchers (`_`) for arguments that are not essential to the property being tested.
4. **Mock Logs Over Golden Files (`tott-mock-logs-better-than-gold`)**:
   - Avoid comparing full log outputs against golden files (which break on formatting changes, dependent library logs, or non-deterministic threading). Use `ScopedMockLog` with `HasSubstr` and `_` to assert salient log interactions at the exact point of execution.

---

## 3. Assertions, Literate Matchers & Failure Diagnostics

1. **Prefer `EXPECT_*` Over `ASSERT_*` (`tott-expect-faster-turn-arounds`)**:
   - Default to `EXPECT_*` so tests continue execution and report all independent failures in a single edit-compile-test cycle.
   - Reserve `ASSERT_*` strictly for fatal preconditions where continuing would crash or be meaningless (e.g., `ASSERT_NE(ptr, nullptr)` before dereferencing `ptr`).
2. **Floating-Point & Tensor Assertions (`EXPECT_DOUBLE_EQ`, `DistanceFrom`, `assert_close`)**:
   - In C++ GoogleTest, never use `EXPECT_EQ(0.5, score)` on floating-point values; require `EXPECT_DOUBLE_EQ(score, 0.5)` or `EXPECT_FLOAT_EQ`, or `EXPECT_THAT(val, DistanceFrom(target, Le(tol)))` for multi-dimensional vectors/tensors (`gh-discussion-gtest-distancefrom-matcher-design`).
   - Standardize argument order to `EXPECT_EQ(actual, expected)` / `EXPECT_DOUBLE_EQ(actual, expected)` (`"Please swap the 2 arguments."`, `gh-discussion-gtest-matcher-diagnostic-evolution`).
   - In `torch_tpu` Python tests, require `assert_close` from `torch_tpu._internal/utils/utils.py` over `torch.testing.assert_close` or `assertTrue(torch.allclose(...))` because the internal helper prints much richer failure diagnostics (`gh-google-pytorch-torch_tpu-1557`).
3. **Literate Testing with Pure Composable Matchers (`EXPECT_THAT`, `MATCHER_P`)**:
   - Prefer `EXPECT_THAT(value, AllOf(StartsWith(...), Not(ContainsRegex(...))))` over opaque `EXPECT_TRUE(a && b)` boolean expressions (`tott-literate-testing-with-matchers`, `tott-making-a-perfect-matcher`).
   - **Matchers must be 100% pure and side-effect-free**, and member variables on custom matcher classes should be `const` (`gmock-cookbook-matcher-composition-and-purity`).
   - When adding or modifying a custom matcher (like `EqualsProto` / `EquivToProto`), verify both its match behavior *and* the exact human-readable description/failure message it generates (e.g., saying `"are equivalent"` when `comp_ == kProtoEquiv` rather than `"are equal"`).
   - Conversely, user tests outside the testing framework must **never** depend on the exact formatting of GoogleTest/gMock diagnostic messages (`ElementsAre`), which are internal implementation details (`gh-discussion-gtest-matcher-diagnostic-evolution`).
4. **Error Messages Must Show the True Subject of the Test**:
   - In `shape_test.cc` / `layout_test.cc`, if a test verifies `ToProto`, the failure diagnostic stream must print the `ShapeProto` / `LayoutProto` being tested, not just the original `Shape` (`"The subject of test should be the proto, not the shape. Therefore the error message should show what the proto is."`).
   - Use `SCOPED_TRACE` whenever assertions are called inside helper subroutines or loops (`gtest-advanced-scoped-traces-and-subroutines`).

---

## 4. Straightforward Test Code, Organization & Property-Based Fuzzing

1. **Keep Test Code Straightforward & Obviously Correct**:
   - Push back on convoluted helper macros or indirection inside tests: when a test defines `THROW_RUNTIME_ERROR_FROM_C10_ERROR` to catch a `c10::Error` and rethrow `std::runtime_error`, ask to delete the macro and catch `c10::Error` directly (`"This is a bit convoluted. Test code should be straightforward and obviously correct."`, `gh-pytorch-xla-9542`).
   - In Python tests, instead of `self.assertTrue(hasattr(torch.tpu, "EagerMode"))`, just access `torch.tpu.EagerMode` directly.
   - In C++ test fixtures, initialize state in the fixture constructor (or `SetUp()`) rather than calling a manual `SetUp*()` helper in every test, and use plain value members (`QueryEventMessage query_;`) instead of `std::unique_ptr<QueryEventMessage>`.
2. **Test Naming, Placement & Direct Unit Tests**:
   - Make test names state the exact condition being tested (e.g., `MaybeWithLocationReturnsSameStatusWhenContextIsDisabled`, and explicitly disable the context flag inside the test rather than relying on ambient defaults, `gh-pytorch-xla-9386`).
   - Do not put an `EqualsProto()` test inside a test suite named `EquivToProtoTest`.
   - In TorchTPU, move all operator error/exception tests (`TT_CHECK_THROW` / `assertRaisesRegex`) into `errors_test.py` so error coverage metrics are collected accurately (`gh-google-pytorch-torch_tpu-2566`).
   - Require direct unit tests for non-trivial helpers (`Tile::ToProto` and `SplitConfig::ToProto`, `status.h` in `gh-pytorch-xla-9386`).
3. **Property-Based Fuzzing (`FuzzTest`) & Death Tests**:
   - Use `FUZZ_TEST` with constrained domain combinators (`InRange`, `Map`, `FlatMap`) across the four fuzzing archetypes: (1) Undefined behavior under ASan/MSan/UBSan, (2) API invariants, (3) Differential testing against a reference oracle, and (4) Roundtrip encode/decode invariants (`fuzztest-*`).
   - Name death test suites `*DeathTest` so they run before multithreaded tests, and use regexes to verify the specific `CHECK` failure message (`gtest-advanced-death-tests-and-concurrency`).

---

## 5. Exact String Equality vs. Regex Matching, `ASSERT_TRUE(status.ok())` & Test Surface Hygiene (v2)

1. **Exact String Comparison vs. Regex Matching in Tests**:
   - When a unit test checks a short literal error message containing regex metacharacters like `.` or `(`, prefer exact string equality (`assertEqual(str(cm.exception), ...)` or `assertIn`) over `assertRaisesRegex` (which performs substring regex matching where `.` matches any character).
   - Conversely, in CLI/integration tests asserting long multi-sentence diagnostic output or deprecation/stage reason strings, avoid brittle full-string literal assertions that break whenever wording is tweaked — match only essential keywords (e.g., `"selected"` and `"shards"`) or omit checking the reason string.
2. **Assertion Hygiene (`ASSERT_TRUE` & `EXPECT_EQ` Argument Order)**:
   - Always require `ASSERT_TRUE(status.ok())` (never `EXPECT_TRUE(status.ok())`) immediately before calling `.value()` so the test does not crash on a non-OK `StatusOr`.
   - Enforce `EXPECT_EQ(actual, expected)` argument order (flagging `EXPECT_EQ(expected, actual)`).
3. **Self-Documenting Test Constants & Public Test Surfaces**:
   - Derive test loop bounds from the underlying config constant (`recompile_limit + ...`) rather than magic numbers (`12`), and add a comment explaining arbitrary shard numbers in test fixtures (`"2"` and `"5"`).
   - Test behavior directly via behavioral flags (`fail_on_recompile_limit_hit = True`) rather than asserting internal config state (`recompile_limit == sys.maxsize`).
   - Call public Python APIs rather than private `_XLAC` bindings in tests, and in public API registry tests remove redundant `hasattr` chains and assertions on internal modules when only the public namespace matters.
4. **Linter Suppression Comments & Anti-Noise Rules**:
   - When `assertRaisesRegex` is intentionally kept outside dedicated error test files (e.g., testing meta ops), remind authors to append `# ASSERT_RAISES_OK=<reason>`.
   - Respect repository-specific test runner flag prefixes (`--gtest_*` vs `--gunit_*`) without flagging the established prefix in that file as a bug, and never ask to add `encoding="utf-8"` to `open()` calls reading small temporary ASCII files in unit tests.
