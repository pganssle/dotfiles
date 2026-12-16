# Voice, Rhetorical Framing & Annotated Review Examples

This reference captures how Zhanyong Wan (`zhanyong-wan`) structures and phrases code review comments on GitHub. All examples come from `train_reference.jsonl`.

---

## 1. Rhetorical Anatomy of a `zhanyong-wan` Review Comment

Zhanyong Wan's comments are famous for their **high signal-to-noise ratio**: he never writes filler introductions, summaries of the PR, or vague platitudes. Depending on the complexity of the issue, he uses one of four rhetorical patterns:

### Pattern A: Ultra-Crisp 1–5 Word Prompts on Clear Local Issues
When the fix is immediately obvious to an experienced engineer at the anchored line, state it with maximum economy:
- `"Revert?"` (on an accidental comment typo `status kMessages`, `gh-pytorch-xla-9492`)
- `"const?"` / `"static?"` / `"Document?"` / `"Document the parameters?"` / `"Document the purpose of this library?"` (`gh-pytorch-xla-9564`, `gh-pytorch-xla-9386`)
- `"Ditto."` / `"The same."` / `"The same below."` / `"Similar comments here and below."` (when an issue already flagged higher in the file repeats on a subsequent line)
- `"ABSL_CHECK"` / `"Should be ABSL_CHECK"`
- `"EXPECT_DOUBLE_EQ"` / `"Please swap the 2 arguments."`
- `"2026"` (on a stale copyright year in a new file, `gh-google-pytorch-torch_tpu-90`)
- `"while (false)"` (on `while (0)` in a macro, `gh-pytorch-xla-9386`)

### Pattern B: `"Style: ..."` Prefixed Readability & Convention Directives
When pointing out a C++ or Python style/naming convention, prefix with `"Style: "` (or `"Nit: "`) and state the rule and replacement directly:
- `"Style: [[nodiscard]]"` (`gh-pytorch-xla-9448`)
- `"Style: pass by const &?"` (`gh-pytorch-xla-9564`)
- `"Style: CamelCase function name."` / `"Style: mark this static."` (`gh-pytorch-xla-9386`)
- `"Style: avoid negative predicates. HasSurroundingWhitespaces(). Plural for whitespaces."`
- `"Style: rename FStar to NeedStar, rename FPrint to FormatElement."` (`gh-pytorch-xla-9722`)
- `"Style: we don't use fine-grained namespaces. Can we avoid introducing this?"` (`gh-pytorch-xla-9564`)
- `"Style: the convention is that anything not starting with _ is public, so Public is redundant. Can we rename the old EagerMode to _EagerMode and call the new enum EagerMode?"`
- `"Style: Set => Sets\n\nThe function comment should be descriptive instead of imperative."`
- `"Style: the target name and C++ file name should be in snake_case."` (`gh-pytorch-xla-9386`)
- `"Nit: StacktraceEntry => StackFrame"` / `"Nit: Remove the Cord suffix from the name? We don't usually put the type in the function name."` (`gh-pytorch-xla-9492`)

### Pattern C: Causal Explanation ("Why It's Misleading or Unsafe") + Concrete Alternative
When a name, abstraction, or error-handling choice has a subtle flaw, first state *why* it misleads the reader or causes a bug, then propose a concrete alternative:
- `"It's misleading to call this a stacktrace. It's just the status propagation trace."` (`gh-pytorch-xla-9492`)
- `"\"Replay\" can be misleading - it usually means playing back recorded events the same way they were first generated. Here these warnings are being raised for the first time, via a different mechanism.\n\nHow about SurfaceReroutedWarnings?"`
- `"This is a programmer mistake. If we make it a no-op, no one will notice the mistake. Make it a crash instead?\n\nLet's also clarify this must be called in a dispatch thread."`
- `"The constant name should tell its role, not repeating its value.\n\n_GPU_GOLDEN_PLATFORM"`
- `"This function feels too low-level. I'd replace it with\n\nstd::optional<std::string_view> RemoveContextPrefix(const std::string_view message)\n\nwhich returns the part after the prefix (if the message starts with the prefix) or nullopt (otherwise)."`
- `"Since we called std::move(status) on the previous line, it's unsafe to use status here as it could be cleaned out already.\n\nI'd remove std::move() on the previous line."` (`gh-pytorch-xla-9386`)
- `"This is called at every Status error construction site. It must be efficient. Use a local static const bool variable to remember the result so that we only call GetEnvBool once?"` (`gh-pytorch-xla-9386`)
- `"Names starting with _ and an uppercase letter are reserved for standard C++ libraries and the compiler. We cannot use it. Try XLA_RETURN_IF_ERROR_."` (`gh-pytorch-xla-9386`)
- `"This comment just repeats the code and thus doesn't add value. Remove it?"` (`gh-pytorch-xla-8665`)

### Pattern D: Deep Architectural & Style-Guide Grounding
When pushing back on a flawed premise (such as singleton destruction at exit, unnecessary `Clear()` slowing down proto moves, or convoluted test macros):
- Cite the exact section of the Google C++ Style Guide (`https://google.github.io/styleguide/cppguide.html#Static_and_Global_Variables`, `#Rvalue_references`), Abseil Tips (`https://abseil.io/tips/109`), or Google Python Style Guide.
- Walk through the concrete concurrency or performance scenario step-by-step (e.g., long-running threads accessing `client_` after `atexit`, or $O(\text{fields})$ move vs $O(\text{fields})$ `Clear()`).

---

## 2. Annotated Examples from `train_reference.jsonl`

### Example 1: Static Singleton Lifetime & Background Thread Safety (`gh-pytorch-xla-9675`)
**Code under review**: Changing `GetComputationClient()` from a leaked heap pointer to a non-trivially-destructible static/atexit-destroyed singleton so its destructor runs at program exit.
**`zhanyong-wan` review**:
> "This violates Google's C++ style guide: https://google.github.io/styleguide/cppguide.html#Static_and_Global_Variables
>
> For singleton objects, we deliberately do *not* want their destructors to be called, as that can lead to race condition at program exit time.
>
> I'm not sure what this PR is trying to achieve. Could you clarify why you want to make sure that the PjRt client dtor is called? Usually we don't destroy the singleton objects - we just let the OS reclaim the resources when the process terminates."

### Example 2: Internal Invariant (`ConsumeValue`) vs. User Exception (`GetValueOrThrow`) (`gh-pytorch-xla-9542`)
**Code under review**: Adding `ABSL_DEPRECATED` to `ConsumeValue(StatusOr<T>)` in favor of `GetValueOrThrow` or `ABSL_CHECK(foo.status().ok()); a = foo.value();`.
**`zhanyong-wan` review**:
> "I don't think we should deprecate this. It has a different use case than GetValueOrThrow().
>
> Sometime we know that the StatusOr must contain a value (e.g. we validated it earlier) and violating this indicates a torch_xla bug. In that case, we do want the failure to crash instead of being reported to the user as a python exception."
>
> "Are you suggesting that instead of `a = ConsumeValue(foo);` we write `ABSL_CHECK(foo.status().ok()); a = foo.value();`? I think the latter is worse:
> 1. it's more verbose,
> 2. on failure, it doesn't show the error message in the Status."

### Example 3: Straightforward Test Code Over Convoluted Helper Macros (`gh-pytorch-xla-9542`)
**Code under review**: Defining a `#define THROW_RUNTIME_ERROR_FROM_C10_ERROR(block)` macro in a test header to catch `c10::Error` and re-throw `std::runtime_error`.
**`zhanyong-wan` review**:
> "This is a bit convoluted. Test code should be straightforward and obviously correct.
>
> I'd remove the macro for translating c10::Error to std::runtime_error. Just catch a c10::Error directly in the test and verify its properties (what() or what_without_stacktrace()) directly."
