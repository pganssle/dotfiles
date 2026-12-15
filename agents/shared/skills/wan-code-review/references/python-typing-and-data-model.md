# Pass 1: Python Data Modeling, Typing & AST/Tooling Hygiene

This reference details Zhanyong Wan's (`zhanyong-wan`) patterns for reviewing Python type annotations, data normalization boundaries, precondition assertions, exception handling, and static analysis / AST tooling. All examples come from `train_reference.jsonl` and `writings_and_talks.jsonl`.

---

## 1. Modern Built-In Generics, Abstract Collections & `Final` Constants

### Built-In Generics (`dict`, `list`, `set`, `tuple`, `X | None`) & `collections.abc`
- Per the Google Python Style Guide, flag legacy `typing.Dict`, `typing.List`, `typing.Optional`, `typing.Sequence`, `typing.Set`, and `typing.Tuple` imports in Python 3.10+ codebases.
- Replace them with built-in generic types (`dict[...]`, `list[...]`, `set[...]`, `tuple[...]`, `X | None`) and `collections.abc.Sequence` / `collections.abc.Mapping` (especially when the file already uses `collections.abc` elsewhere).
- **Important Exception — Preserve Existing `Optional[T]` Convention in File**: When a Python file already imports and uses `typing.Optional`, do **not** ask to replace `Optional[T]` with `T | None`. Instead, require type parameters on bare generic containers (`Optional[dict[str, Any]]` instead of bare `Optional[dict]`) and explicit `-> None` return type annotations on all methods (including `__init__` and parser/visitor callback methods).
- **Private Attributes on Helper/Parser Classes & Import Aliases**:
  - Prefix internal state attributes on HTML/config parser or helper classes with a leading underscore (`_current_link`, `_current_text`) when they are not part of the class's public API.
  - Ensure function import aliases use `snake_case` (`from ... import func as internal_func`), never `CamelCase`.
  - Never nitpick alphabetical ordering of `import` statements or ask to add `encoding="utf-8"` to `open()` calls reading small temporary ASCII files in unit tests.
- **Voice**:
  > *"Per the Google Python Style Guide, prefer built-in generic types (`dict`, `list`, `set`, `tuple`, `X | None`) and `collections.abc.Sequence` over `typing.Dict`, `List`, `Optional`, `Sequence`, `Set`, `Tuple`."*

### `Final[...]` on Module Constants & Public Constant Reuse
- Use `Final[Sequence[str]]`, `Final[frozenset[str]]`, `Final[re.Pattern[str]]` on module-level constants.
- When a test file needs the same constant list of directories or prefixes as the production module (e.g., `_DEFAULT_SCAN_SUBDIRS`), expose the constant publicly (`DEFAULT_SCAN_SUBDIRS`) and reuse it in the test instead of duplicating the list.

---

## 2. Producer Boundary Normalization & Precondition Assertions

### Normalize Data Once at the Producer Boundary
- When a producer constructs a list of items (such as `changed_files` from git/CLI output) and downstream consumers defensively filter out empty strings (`non_empty = [f for f in changed_files if f.strip()]`), push the normalization to the producer boundary so callers guarantee non-empty paths:
  - At the consumer: *"The caller should guarantee that the paths aren't empty."*
  - At the producer: *"We should normalize changed_files here to remove empty paths, instead of relying on all consumers to filter out empty paths."*

### Assert Essential Preconditions Instead of Meaningless `if` Branches
- When code wraps an essential operation in `if workspace_dir.is_dir():` even though the entire program or function is meaningless if `workspace_dir` is not a directory, flag the `if` statement:
  > *"Shouldn't we assert this? The code is meaningless if workspace_dir is not a directory."*

### Extract Cohesive Helper Functions & Maintainable Multi-Item Patterns
- When a conditional block in `main()` computes a distinct value (such as `if base_sha and not disable_bazel_diff:` computing `changed_files`), ask to extract the body into a focused helper function (`Extract the if body to a get_changed_files() function?`).
- When a single giant concatenated regex string matches many file patterns (`r"(\.md$|^docs/|(^|/)OWNERS|^LICENSE|^\.clang|^\.gitignore|..."`), point out that it is hard to maintain and recommend structuring it as a sequence of patterns joined together, matching existing tuple constants in the file.

---

## 3. No Silent Exception Swallowing & No Dead Shims

### Never Swallow Parse or I/O Errors Silently in Tools/Scanners
- Flag `except SyntaxError: pass` or `except Exception as e: logging.error(...)` in linters, AST scanners, and build/test utilities.
- **Why**: Silently swallowing parse or read errors without failing the run can mask broken files as having "0 findings". Let exceptions propagate or re-raise as `RuntimeError`.

### Delete Unreachable Code & Premature Compatibility Shims in New Files
- In brand-new modules with no external callers, flag:
  - Unused function parameters (`rel_path: str`, `*unused_args: Any`) and backward-compatibility wrapper functions (`scan_documentation`).
  - Unreachable runtime checks inside static tools (e.g., checking `if mod_name in sys.modules:` inside a static AST scanner that never imports the target package).
  - Redundant repeated fields in generated YAML/JSON schemas (e.g., repeating `category:` and `stage: Internal` on every entry when top-level keys already group by category).

---

## 4. Static Analysis, AST Visitor & Notebook Auditing Completeness

When reviewing an AST visitor (`ast.NodeVisitor`), code scanner, or linter:
1. **Direct Symbol Imports (`visit_Name`)**: If `visit_ImportFrom` records imported symbols in `self.aliases`, verify that `visit_Name` also checks `self.aliases`! Checking `self.aliases` only in `visit_Attribute` misses direct calls like `from pkg._internal import foo; foo()`.
2. **Chained Calls, Local Instances & Reflection**: Verify whether `visit_Attribute` handles attributes on call results (`a.b()._c`), private method calls on local instances (`tracer = utils.OpTracer(); tracer._pformat()`), and `getattr`/`hasattr` calls.
3. **Avoid Duplicate Parent/Child Attribute Reporting**: In `visit_Attribute`, calling `self.generic_visit(node)` visits child `ast.Attribute` nodes on the same line, recording both `a.b.c` and `a.b` for the same line.
4. **Regex vs. AST Overlap & Token False Positives**:
   - Running a raw-text regex scanner on `.py` files in addition to AST visiting will falsely match package prefixes inside `from pkg._internal.sub import mod` lines.
   - Matching any 4+ character uppercase token against environment variable names (`NPROC`) will trigger false positives on ordinary Python constants or prose comments.
5. **Jupyter Notebook (`.ipynb`) Line Numbers & File Discovery**:
   - Parsing `.ipynb` code cells in isolation produces 1-based line numbers *within the cell* rather than the actual line number in the `.ipynb` file. Map cell lines back to the raw `.ipynb` file lines.
   - Check that documentation/example scanners cover all relevant file types (`.py`, `.ipynb`, `.md`, `.sh`, and Marimo `docs/source/` files) while excluding developer policy docs (`docs/developers/`) that intentionally mention internal APIs.
