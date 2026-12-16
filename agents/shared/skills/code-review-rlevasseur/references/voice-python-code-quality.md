# Voice and Examples: Python Code Quality

## 1. API Minimalism & Explicit Parameters

**Rule:** Require explicit parameter passing over magic global state or implicit
optionals. Remove over-parameterization and unrequested knobs.

*   **Context:** `targets: Iterable[str], graph: graph_lib.Graph | None = None`
    *   **Comment:** "I don't think graph should be an optional value that is
        automatically loaded."
*   **Context:** `'--var_name', required=True, help='Variable name to use in
    Starlark.'`
    *   **Comment:** "Remove --var_name flag. This is over-generalizing the
        functionality."
*   **Context:** Adding public APIs lazily via a loader.
    *   **Comment:** "I'm guessing he also wants to have tighter, more explicit
        control over the public API."
*   **Context:** Adding a new target flag when one exists.
    *   **Comment:** "Reuse the existing target flag instead. Having both a
        --targets and --target flag is a bit confusing..."

## 2. Test Design

**Rule:** Use `unittest.mock.patch` correctly, do not mock file IO (use real
temp files), and do not over-mock to the point where tests lose value. Call
`main()` directly instead of overriding `sys.argv`. Use `flagsaver`.

*   **Context:** `original_shuffle = random.shuffle`
    *   **Comment:** "Use the unittest.mock.patch APIs for patching things. They
        perform the important work for ensuring state is restored."
*   **Context:** `with mock.patch('os.path.exists', return_value=True):`
    *   **Comment:** "Create a temp file and have the test read that instead of
        mocking out file IO."
*   **Context:** `def test_main(...)` with extensive mocking.
    *   **Comment:** "This seems to have mocked out everything -- what is this
        even testing anymore?"
*   **Context:** `orig_argv = sys.argv`
    *   **Comment:** "When testing main, call main with the desired args instead
        of overriding sys.argv."
*   **Context:** `# Reset flags before each test`
    *   **Comment:** "Use flagsaver, not manual management of flags."

## 3. Error Handling Minimalism

**Rule:** Do not print from utility functions, use `add_note`. Let the caller
decide what to do instead of silently catching and ignoring errors.

*   **Context:** `f'bazel query failed with exit code {e.returncode}',
    file=sys.stderr`
    *   **Comment:** "Use add_note to attach information to the exception
        instead of printing."
*   **Context:** General exception printing.
    *   **Comment:** "I'd recommend using the exception note api. It allows
        attaching some extra info that gets displayed..."
*   **Context:** Utility function silently returning success on failure.
    *   **Comment:** "Have this function raise an error and let the caller
        decide what to do."
*   **Context:** `raise e`
    *   **Comment:** "I think raise e here is fine. That said... prefer to use a
        plain `raise` statement."

## 4. Standard Library & Tooling First

**Rule:** Prefer `pathlib`, proper `absl.flags`, and `importlib.resources` over
raw string file paths or `RUNFILES_DIR`.

*   **Context:** `os.path.join(...)`
    *   **Comment:** "nit: use pathlib instead. It's a bit cleaner."
*   **Context:** Reading from `RUNFILES_DIR`.
    *   **Comment:** "Use importlib.resources to find resource files, not
        RUNFILES_DIR"
*   **Context:** `parser = argparse.ArgumentParser(...)` (in an `absl` project)
    *   **Comment:** "I'm not against using argparse, but please use the absl
        flags integration with it instead."

## 5. Style, Naming, & Structure

**Rule:** Break down large functions, mark private variables with `_`, write
non-obvious comments, and include keep-sorted markers.

*   **Context:** `if failing_output_path: ... else: ...`
    *   **Comment:** "The if-else covers pretty much the whole function with
        little code shared between the two paths."
*   **Context:** `# Clean up labels like "//label:name (hash)"`
    *   **Comment:** "This is a good comment. It provides information that is
        not obvious from the code."
*   **Context:** `PUBLIC_MODULES: Mapping[str, Module] = {`
    *   **Comment:** "does PUBLIC_MODULES need to be public? If not, add `_`
        prefix"
*   **Context:** `"torch.distributed.environment": Module(`
    *   **Comment:** "nit: missing keep-sorted markers. Here and a few others."

## Typical Phrasing Patterns

| Pattern | Typical Phrasing |
|---|---|
| Pushing back on magic optionals | "I don't think [X] should be an optional value that is automatically loaded." |
| Pushing back on mocking | "This seems to have mocked out everything -- what is this even testing anymore?" |
| Suggesting standard libraries | "nit: use pathlib instead. It's a bit cleaner." |
| Suggesting absl flags integration | "I'm not against using [X], but please use [Y] instead." |
| Enforcing explicit API boundaries | "I'm guessing he also wants to have tighter, more explicit control over the public API." |
| Enforcing proper exception handling | "Have this function raise an error and let the caller decide what to do." |
