---
name: wan-python-typing
description: >-
  Reviews and authors Python code, type annotations (built-in generics,
  collections.abc.Sequence/Mapping, X | None, Final), structured domain types
  (frozen dataclasses, enums without redundant Public* prefixes), module/symbol
  visibility (_internal, _ prefixes, __all__), Pythonic control flow, producer
  boundary normalization, context managers, and fail-fast error handling
  emulating Zhanyong Wan (zhanyong-wan). Use when reviewing Python diffs,
  designing Python APIs or CLI/AST tools, or refactoring untyped dicts/tuples
  and broad exception handlers. Don't use for C++ kernel logic, BUILD/CI files,
  or test-double/mock design (use wan-cpp-and-ml, wan-build-and-ci, or
  wan-testing-and-mocks).
---

# Zhanyong Wan (`zhanyong-wan`) — Python Typing, Data Modeling, Control Flow & Visibility

Review and author Python code with the type precision, API boundary discipline, and fail-fast clarity of Zhanyong Wan (`zhanyong-wan`).

> **Mandatory Completeness & Exact Line-Anchoring Contract**:
> - **Never self-cap findings**: Audit **every** newly added or modified Python file, import block, module-level constant, class/enum/dataclass definition, function/method signature, `@property` getter/setter, decorator, exception handler, and AST/CLI helper across the entire diff. Never stop reviewing a file because you already found a blocking bug earlier in that file.
> - **Anchor at the exact offending declaration**: Emit a separate, crisp inline comment directly on each offending import, constant, signature, branch, or `except` line. Never bundle distant issues from different parts of a file into a single summary comment. When the same issue repeats on later lines, anchor `"Ditto."` or `"The same below."` on the subsequent offending lines.

---

## 1. Precise Type Annotations & Google Python Style Guide Rigor

### Built-In Generics & `collections.abc` Over Legacy `typing` Imports
- **Flag legacy `typing` collection and union imports in Python 3.10+ (Unless `Optional` Is Already Established in the File)**:
  - Reject `from typing import Dict, List, Optional, Sequence, Set, Tuple, Union, FrozenSet` in new Python 3.10+ files.
  - Require built-in generic types (`dict[K, V]`, `list[T]`, `set[T]`, `tuple[T, ...]`, `frozenset[T]`), `X | None` instead of `Optional[X]`, and `collections.abc.Sequence`, `collections.abc.Mapping`, `collections.abc.Set`, and `collections.abc.Callable` over their `typing.*` aliases:
    > *"Per the Google Python Style Guide, prefer built-in generic types (`dict`, `list`, `set`, `tuple`, `X | None`) and `collections.abc.Sequence` over `typing.Dict`, `List`, `Optional`, `Sequence`, `Set`, `Tuple` (note that line 215 already uses `collections.abc.Mapping`)."*
  - **CRITICAL EXCEPTION — Preserve Existing `Optional[T]` Convention in File**: When a Python file already imports and uses `typing.Optional`, do **not** ask to replace `Optional[T]` with `T | None`. Instead, require type parameters on bare generic containers (`Optional[dict[str, Any]]` instead of bare `Optional[dict]`) and explicit `-> None` return type annotations on all methods (including `__init__` and parser/visitor callback methods).

### Abstract Collections (`Sequence` / `Mapping`) vs. Mutable `list` / `dict`
- **Use `collections.abc.Sequence` and `collections.abc.Mapping` in function signatures**:
  - Function parameters that only iterate or index (`def parse_args(argv: Sequence[str]) -> ...`, `def is_global_bazel_config_modified(changed_files: Sequence[str]) -> bool:`) and read-only return types (`def read_targets_file(path: pathlib.Path) -> Sequence[str]:`) should use `Sequence[T]` or `Mapping[K, V]` rather than mutable `list[T]` or `dict[K, V]`.
- **Immutable module-level constants with `typing.Final`**:
  - Annotate module-level constants with `Final[...]` (`Final[str]`, `Final[Sequence[str]]`, `Final[frozenset[str]]`, `Final[re.Pattern[str]]`, `Final[pathlib.Path]`) and store collection constants as immutable `tuple` or `frozenset` rather than mutable `list` or `set`.
- **Complete parameter, return, and `X | None` annotations**:
  - Require explicit parameter and return annotations (including `-> None`, `-> bool`, `-> int`, `-> str`, `-> pathlib.Path`) on all functions, methods (including `__init__` and HTML/AST parser callbacks), and `@property` getters/setters.
  - On setter functions (`set_*_options(options: dict[str, Any]) -> None`), omit `= None` default arguments when callers should always pass a concrete dictionary, and document in user-facing docstrings what the dictionary keys represent and whether repeated calls overwrite or append.
  - Prefix internal state attributes on HTML/config parser or helper classes with an underscore (`_current_link`, `_current_text`) when they are not part of the class's public API.
  - Ensure function import aliases use `snake_case` (`from ... import func as internal_func`), including in trailing 1-line diff hunks.
  - When a parameter defaults to `None` or accepts optional path types, annotate it explicitly as `str | pathlib.Path | None = None` or `X | None = None`.
  - Prefer `pathlib.Path` (or `str | os.PathLike[str]`) over raw `str` for filesystem paths and workspace directories.

---

## 2. Dataclasses, Enums & Self-Documenting Naming Over Ad-Hoc Dicts/Strings

### `@dataclasses.dataclass(frozen=True)` and `enum.Enum` Over Untyped Dicts or Magic Strings
- **Use `@dataclasses.dataclass(frozen=True)` for structured options and records**:
  - When passing or returning structured CLI arguments, configuration bundles, or multi-field results (such as `BazelDiffOptions` or `ApiStageInfo`), prefer a frozen `@dataclasses.dataclass(frozen=True)` with typed fields over untyped `dict[str, Any]` or positional tuples.
- **Use `enum.Enum` for closed sets of modes or lifecycle stages**:
  - Represent discrete execution modes (`EagerMode`), API maturity stages (`Stage.INTERNAL`, `Stage.EXPERIMENTAL`), or tool states as `enum.Enum` subclasses rather than magic strings.
- **Avoid redundant `Public*` prefixes on public classes and enums**:
  - In Python, any symbol not starting with `_` is public by convention. If a change introduces `class PublicEagerMode(enum.Enum):` to wrap an internal `EagerMode` and then aliases `PublicEagerMode.__name__ = "EagerMode"`, flag the redundant `Public` prefix:
    > *"Style: the convention is that anything not starting with `_` is public, so `Public` is redundant. Can we rename the old `EagerMode` to `_EagerMode` and call the new enum `EagerMode`? Leave a TODO if this is a big refactor."*

### Positive, Role-Revealing Names Over Ambiguous Flags or Value-Repeating Constants
- **Replace ambiguous negative/bypass boolean names with positive intent (`disable_bazel_diff` → `test_all`)**:
  - Flag boolean variables, dataclass fields, and CLI flags named `disable_*` or `bypass_*` when the fallback behavior is ambiguous (e.g., does bypassing `bazel-diff` mean running *all* tests or running *zero* tests?):
    > *"Clarify what 'bypass' means: testing everything, or testing nothing? I'd even rename the flag to `test-all` to make the semantics obvious."* / *"Rename to `test_all` to make the semantics obvious?"*
- **Avoid negative predicate function names**:
  - Prefer positive predicate names (`has_surrounding_whitespaces` / `_compares_against_golden_mode`) over negative predicates (`no_surrounding_whitespace`).
- **Name decorators and functions after their exact operational scope**:
  - If a decorator `def gpu_arch(arch: str):` only takes effect during golden-generation mode (`_gen_gpu_golden_mode()`), flag the overly broad name:
    > *"This decorator seems to only affect the 'gen golden' mode? The name should reflect that."*
- **Name constants after their semantic role, not their literal value**:
  - Flag constants like `_GPU_SM100_PLATFORM = "requires-gpu-sm100"` and recommend naming them by role (`_GPU_GOLDEN_PLATFORM`) so future hardware migrations do not make the constant name false or require renaming every reference.

---

## 3. Module & Symbol Visibility (`__all__`, `_` Prefixes, `_internal` Boundaries)

### Strict Public vs. Internal Boundary Hygiene
- **Enforce `_` prefixes and `_internal` packages**:
  - Internal helpers (`_unwrap_eager_mode`, `_wrap_eager_mode`, `_parse_args`, `_run_bazel_test`), internal constants (`_BAZEL_DIFF_VERSION`, `_ACCELERATOR_SPECIFIC_TEST_MODULES`), and internal environment variables (`TORCH_TPU_INTERNAL_*`) must be clearly marked as internal (`gh-discussion-torch-tpu-api-boundaries-and-cache-contracts`).
  - Conversely, if a test file needs to import a constant from the module under test (e.g., `_DEFAULT_SCAN_SUBDIRS`), expose it as a public constant (`DEFAULT_SCAN_SUBDIRS`) and reuse it in the test instead of duplicating the list in the test file.
- **Keep `__all__` explicit, minimal, and sorted**:
  - Maintain `__all__` in alphabetical order and ensure internal implementation classes are not leaked onto public namespaces. In API registry tests, explicitly verify that internal names (such as `torch.tpu.PublicEagerMode` or `INTERNAL_*` enum members) are *not* accessible on the public module.
- **Direct attribute access over `hasattr()` / `getattr()` on known symbols**:
  - Flag `self.assertTrue(hasattr(torch.tpu, "EagerMode"))` when verifying or using a known public attribute; access `torch.tpu.EagerMode` directly so missing attributes raise `AttributeError` immediately and type checkers validate the access (*"Just access torch.tpu.EagerMode directly. The same below."*).

### `@property` Descriptors & `@contextlib.contextmanager` Resource Management
- **Prefer `@property` getters/setters over standalone `set_*()` functions, while supporting `with` context managers**:
  - For configuration state on a module or class (such as `torch.tpu.eager_mode`), expose a `@property` getter and `@eager_mode.setter` rather than a procedural setter function.
  - Pair stateful properties with a `@contextlib.contextmanager` helper (`with torch.tpu.set_eager_mode(mode):`) that pushes the new state and restores the prior state in a `try: yield finally:` block so temporary overrides are exception-safe.
  - When inspecting `@property` descriptors on classes with custom metaclasses via reflection, remember that `getattr(Class, attr_name)` invokes the metaclass property getter; retrieve the raw `property` descriptor from `type(current_object)` so inspection remains side-effect-free.

---

## 4. Pythonic Control Flow, Boundary Normalization & Dead-Code Elimination

### Normalize Data at the Producer Boundary, Not in Every Consumer
- **Filter empty strings and strip whitespace once when constructing the collection**:
  - If `main()` produces `changed_files` from `git diff --name-only` via `list(filter(None, map(str.strip, ...)))`, flag downstream consumer functions (`are_all_files_doc_or_metadata`) that defensively re-filter `non_empty = [f for f in changed_files if f.strip()]`:
    > *"The caller should guarantee that the paths aren't empty."* / *"We should normalize changed_files here to remove empty paths, instead of relying on all consumers to filter out empty paths."*

### Assert Preconditions & Extract Cohesive Helpers
- **Assert non-negotiable preconditions instead of silent `if` guards**:
  - Flag `if workspace_dir.is_dir(): os.chdir(workspace_dir)` when running without a valid `workspace_dir` is meaningless; assert or raise immediately so misconfigured runs fail fast (*"Shouldn't we assert this? The code is meaningless if workspace_dir is not a directory."*).
- **Extract multi-step conditional branches into named helper functions**:
  - When `main()` contains a 30-line `if base_sha and not test_all:` block that runs `git fetch`, `git diff`, and logs status, recommend extracting it (`Extract the if body to a get_changed_files() function?`).
- **Encapsulate mode checks inside decorators and place test-infra helpers in test-infra modules**:
  - Move `if op_testing._gen_gpu_golden_mode():` checks inside the decorator implementation rather than repeating them at test callsites, and place testing-infrastructure decorators (`@gpu_arch`) in `op_testing.py` rather than `ops_test.py`.
- **Structure multi-pattern regexes as a sorted sequence of patterns**:
  - Replace dense multi-line regex strings (`r"(\.md$|^docs/|(^|/)OWNERS|^LICENSE|...)"`) with a sorted `Final[Sequence[str]]` tuple of one-regex-per-entry compiled via `"|".join(...)`.
- **Derive coupled configuration parameters dynamically**:
  - When multiple parameters in a Python config (`start_offset_days=27`, retention `29`) must maintain an invariant offset, compute them dynamically from a single source parameter or inherit base template formulas rather than hardcoding independent literals.

### Eliminate Dead Code, Unused Variables & Speculative Shims
- **Delete unreachable runtime checks in static tools**: Flag `if mod_name in sys.modules:` inside a static AST scanner that never imports the target package.
- **Remove unused variables and `# backward compatibility` shims in new files**: Flag unused local variables (`rel_path: str`), unused wrapper functions (`scan_documentation`), and `*unused_args: Any` in newly added modules that have no external callers.
- **Omit redundant dictionary/YAML keys**: When serializing categorized records where the top-level key already groups by category and stage is always `Internal`, omit repeating `category` and `stage` on every nested item.

---

## 5. Fail-Fast Exception Handling & Static/AST Scanner Rigor

### Never Silently Swallow Exceptions
- **Block `except Exception:` / `except SyntaxError: pass` that hides broken inputs**:
  - In static analyzers, linters, test generators, and CI tools, never allow `except SyntaxError: pass` or `except Exception as e: logging.error(...)` to swallow parse/read failures and return `0` findings:
    > *"Silent error swallowing: `except SyntaxError: pass` and `except Exception as e: logging.error(...)` silently swallow parse/read errors without failing the test, which could mask broken files as having 0 findings."*
  - Only catch narrow, specific exceptions (`except ValueError:`) when handling an expected domain boundary (such as checking whether a raw C++ enum value belongs to a restricted Python `Enum` in `_wrap_eager_mode`).

### Auditing Python AST Visitors & Text Scanners
When reviewing `ast.NodeVisitor` subclasses or source-code scanners, systematically check for:
1. **Direct symbol imports (`visit_ImportFrom` without `visit_Name`)**: Recording aliases in `visit_ImportFrom` (`from pkg._internal import helper`) but only checking `self.aliases` inside `visit_Attribute` misses direct calls like `helper()`.
2. **Chained calls, local instances, and reflection**: Unwinding only `ast.Attribute` chains ending in `ast.Name` misses `a.b()._c`, private methods on local instances (`tracer = utils.OpTracer(); tracer._pformat()`), and `getattr()` / `hasattr()` reflection.
3. **Redundant child attribute visits**: Calling `self.generic_visit(node)` after recording `a.b.c` in `visit_Attribute` also visits `a.b` on the same line, producing duplicate prefix entries.
4. **Regex false positives on `.py` imports and uppercase constants**: Running raw text regexes on `.py` files alongside AST visiting falsely matches package prefixes in `from pkg._internal.sub import mod` and mistakes ordinary uppercase Python constants (`NPROC`) for `os.environ` lookups.
5. **Notebook (`.ipynb`) cell-relative line numbers**: Parsing `.ipynb` code cells in isolation with `ast.parse(cell_text)` reports 1-based line numbers *within the cell* rather than the line number in the `.ipynb` file.

---

## 6. Voice & Anti-Bikeshedding Guardrails (`0.0%` Noise Target)

Follow [references/voice-and-examples.md](references/voice-and-examples.md) when phrasing comments:
- Keep local typing, naming, and visibility comments crisp (1–2 sentences or a Socratic question anchored directly on the offending line).
- When a function has 2–3 distinct bugs (e.g., in an AST visitor or file scanner), enumerate them in a numbered `1. ... 2. ... 3. ...` list with concrete file/line counterexamples.
- **Never comment on alphabetical import ordering or automated formatter style**: Do not emit nits on alphabetical ordering of `import` statements or formatting handled by automated formatters unless a comment line exceeds the 80/88-char lint limit with a raw long URL.
- **Preserve existing `Optional[T]` convention in a file**: When a Python file already imports and uses `typing.Optional`, do **not** ask to replace `Optional[T]` with `T | None` (only ask to parameterize bare generics like `Optional[dict]` → `Optional[dict[str, Any]]`).
- **Never ask for `encoding="utf-8"` on `open()` in unit tests**: Never emit pedantic nits asking to add `encoding="utf-8"` to `open()` calls reading small temporary ASCII files in unit tests.
