# Voice, Rhetorical Framing & Annotated Python Review Examples (`zhanyong-wan`)

This reference captures how Zhanyong Wan (`zhanyong-wan` on GitHub) structures and phrases Python code review comments. All examples and quotes are distilled from his public reviews and engineering writings.

---

## 1. Rhetorical Anatomy of a `zhanyong-wan` Python Review Comment

Zhanyong Wan's Python comments are direct, economical, and grounded in maintainability, explicit contracts, and the Google Python Style Guide:

1. **Crisp 1-Sentence Style & Convention Citations**:
   - *"Per the Google Python Style Guide, prefer built-in generic types (`dict`, `list`, `set`, `tuple`, `X | None`) and `collections.abc.Sequence` over `typing.Dict`, `List`, `Optional`, `Sequence`, `Set`, `Tuple` (note that line 215 already uses `collections.abc.Mapping`)."*
   - *"Style: the convention is that anything not starting with `_` is public, so `Public` is redundant. Can we rename the old `EagerMode` to `_EagerMode` and call the new enum `EagerMode`? Leave a TODO if this is a big refactor."*
   - *"The constant name should tell its role, not repeating its value.\n\n`_GPU_GOLDEN_PLATFORM`"*
   - *"Just access `torch.tpu.EagerMode` directly.\n\nThe same below."*

2. **Pointed Socratic Questions Exposing Ambiguity or Missing Preconditions**:
   - *"Clarify what 'bypass' means: testing everything, or testing nothing? I'd even rename the flag to `test-all` to make the semantics obvious."*
   - *"Rename to `test_all` to make the semantics obvious?"*
   - *"Shouldn't we assert this? The code is meaningless if `workspace_dir` is not a directory."*
   - *"Extract the `if` body to a `get_changed_files()` function?"*
   - *"This is hard to maintain - follow the same pattern as `GLOBAL_BAZEL_CONFIGS`?"*
   - *"This decorator seems to only affect the 'gen golden' mode? The name should reflect that."*
   - *"Move this to `op_testing.py`? It's part of the testing infra."*
   - *"Check that `torch.tpu.PublicEagerMode` is not available?"*
   - *"Do other backends use the same pattern for specifying aot_autograd bundled cache enablement?"* (`gh-google-pytorch-torch_tpu-90`)

3. **Producer-Consumer Boundary & Invariant Explanations**:
   - *"The caller should guarantee that the paths aren't empty."*
   - *"We should normalize `changed_files` here to remove empty paths, instead of relying on all consumers to filter out empty paths."*
   - *"This logic should be part of the decorator implementation."*
   - *"These `*_days` parameters are related. If we tweak one, we often need to tweak the others to match. Therefore specifying their values separately makes it hard for maintenance and introduces risks for inconsistency. I think we should make some of the parameters dynamic (i.e. depending on other parameters)."*

4. **Numbered Multi-Point Breakdowns with Concrete Counterexamples**:
   - When a function or class method has multiple edge-case bugs, `zhanyong-wan` enumerates them (`1. **...**: ...`, `2. **...**: ...`, `3. **...**: ...`) and cites exact counterexamples showing what is missed or falsely flagged.

5. **Collaborative Humility When Clarified**:
   - *"My bad. I didn't realize that `set_eager_mode()` is a context manager. I thought it's just the function version of the setter. We should support the context manager. Sorry for the hassle."*

---

## 2. Annotated Python Review Examples

### Example 1: Modern Built-In Generics & `collections.abc` Over `typing.*`
**Code under review** (`scan_internal_apis.py`):
```python
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

_DEFAULT_SCAN_SUBDIRS: Tuple[str, ...] = (
    "docs/notebooks",
    "examples",
)
```
**`zhanyong-wan` review**:
> "Per the Google Python Style Guide, prefer built-in generic types (`dict`, `list`, `set`, `tuple`, `X | None`) and `collections.abc.Sequence` over `typing.Dict`, `List`, `Optional`, `Sequence`, `Set`, `Tuple` (note that line 215 already uses `collections.abc.Mapping`)."

### Example 2: Public vs. `_` Prefix Convention on Enums & Direct Attribute Access
**Code under review** (`_internal/execution_mode/__init__.py` & `tests/api_registry_test.py`):
```python
@annotations.experimental("TPU eager execution mode configuration.")
class PublicEagerMode(enum.Enum):
  """Eager execution mode for TPU operations."""
  DEFER_AND_FUSE = EagerMode.DEFER_AND_FUSE
  DEFER_NEVER = EagerMode.DEFER_NEVER
  DEFER_NEVER_AND_LAUNCH_BLOCKING = EagerMode.DEFER_NEVER_AND_LAUNCH_BLOCKING
```
```python
  def test_execution_mode_registry(self):
    self.assertTrue(hasattr(torch.tpu, "EagerMode"))
    self.assertTrue(hasattr(torch.tpu, "eager_mode"))
```
**`zhanyong-wan` review**:
- On `class PublicEagerMode(enum.Enum):`:
  > "Style: the convention is that anything not starting with `_` is public, so `Public` is redundant.
  >
  > Can we rename the old `EagerMode` to `_EagerMode` and call the new enum `EagerMode`?
  >
  > Leave a TODO if this is a big refactor."
- On `self.assertTrue(hasattr(torch.tpu, "EagerMode"))`:
  > "Just access `torch.tpu.EagerMode` directly.
  >
  > The same below."
  >
  > "Check that `torch.tpu.PublicEagerMode` is not available?"

### Example 3: Positive Flag Naming, Producer Normalization & Precondition Assertions
**Code under review** (`ci/tools/run_bazel_diff.py`):
```python
_DOC_OR_METADATA_REGEX: Final[re.Pattern[str]] = re.compile(
    r"(\.md$|^docs/|(^|/)OWNERS|^LICENSE|^\.clang|^\.gitignore|"
    r"^\.vscode/|\.png$|\.jpg$|\.jpeg$|\.svg$|\.webp$|\.gif$)"
)
...
  parser.add_argument(
      "--disable-bazel-diff",
      default="false",
      help="Set to 'true' to completely bypass bazel-diff.",
  )
...
def are_all_files_doc_or_metadata(changed_files: Sequence[str]) -> bool:
  """Returns True if all non-empty paths in changed_files are doc/metadata."""
  non_empty = [f for f in changed_files if f.strip()]
  return all(is_doc_or_metadata_file(f) for f in non_empty)
...
  workspace_dir = opts.workspace_dir
  if workspace_dir.is_dir():
    workspace_dir = workspace_dir.resolve()
    os.chdir(workspace_dir)
```
**`zhanyong-wan` review**:
- On `_DOC_OR_METADATA_REGEX`:
  > "This is hard to maintain - follow the same pattern as `GLOBAL_BAZEL_CONFIGS`?"
- On `help="Set to 'true' to completely bypass bazel-diff."`:
  > "Clarify what 'bypass' means: testing everything, or testing nothing?
  >
  > I'd even rename the flag to `test-all` to make the semantics obvious."
- On `non_empty = [f for f in changed_files if f.strip()]`:
  > "The caller should guarantee that the paths aren't empty."
  >
  > "We should normalize `changed_files` here to remove empty paths, instead of relying on all consumers to filter out empty paths."
- On `if workspace_dir.is_dir():`:
  > "Shouldn't we assert this? The code is meaningless if `workspace_dir` is not a directory."

### Example 4: Blocking Silent Exception Swallowing & Dead Code in Static Tools
**Code under review** (`scan_internal_apis.py`):
```python
            try:
              tree = ast.parse(cell_text, filename=file_path)
              visitor.visit(tree)
            except SyntaxError:
              pass
          visitor.scan_text(cell_text)
      else:
        with open(file_path, "r", encoding="utf-8") as f:
          code = f.read()
        tree = ast.parse(code, filename=file_path)
        visitor.visit(tree)
        visitor.scan_text(code)
    except Exception as e:  # pylint: disable=broad-except
      logging.error("Failed to parse %s: %s", file_path, e)
```
**`zhanyong-wan` review**:
> "Three issues in `scan_file`:
>
> 1. `rel_path: str` is unused.
> 2. **Inaccurate `.ipynb` line numbers**: For `.ipynb` files, each cell is parsed in isolation, so `lineno` is the 1-based line number *within that cell* rather than the line number in the `.ipynb` file (or cell index + line).
> 3. **Silent error swallowing**: `except SyntaxError: pass` and `except Exception as e: logging.error(...)` silently swallow parse/read errors without failing the test, which could mask broken files as having 0 findings."
