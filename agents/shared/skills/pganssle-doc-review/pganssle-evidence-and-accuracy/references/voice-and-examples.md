# Voice & Examples — Evidence, Accuracy & Docs-as-Code

Paraphrased from real, public `pganssle` reviews (PEP discussions, PEP pull requests, CPython and packaging documentation PRs). Entries marked *(synthetic)* are generic shapes for situations the public corpus doesn't cover. Reuse the move, not the specifics.

## Quantification *(synthetic shapes)*

> We should quantify this problem — and use the same number in "Expected benefits" so we can tell whether we got there.

> Can we quantify "a lot"? Maintaining backwards compatibility across many Python versions has been a bit of a pain, but not as bad as everyone thinks.

> Why "explosion"? These aren't multi-dimensional, so in the steady state they'd be removed about as fast as they're added. Do we have numbers on how often this comes up?

> How fast is "real-time"? Is there a minimum latency target?

## Precision & Hedging

> I think "certainly" is still a bit strong here, I'd probably go with "likely" or something softer, but I don't feel strongly about it.

> Is there *evidence* that this is the main reason? This is not a bad supposition, but I think "The main reason *is*" is a bit strong without any evidence.

## Demonstration Instead of Argument

> Unless I'm misunderstanding you, I don't think `pip` has a problem with cycles in dependency graphs. To demonstrate, here's a gist: three packages with a cycle, each built with a minimal `pyproject.toml`, then installed with `pip install --no-index -f wheels`: `Successfully installed pkga-0.1.0 pkgb-0.1.0 pkgc-0.1.0`.

> On my 2019 laptop, from a fresh clone, I can build the whole thing in 2m50s (with `make -j`, and admittedly it taxes the machine)… After the initial build, incremental builds are in seconds. If build times were 2× slower that would be acceptable for a significant reduction in security-critical bugs, but I wouldn't love it if it were much slower than that.

> Even if you want to single-source this, it's actually not terribly difficult to generate the other file from the existing one: <five-line script>. This is not a huge barrier for the rare cases that actually want it.

## Fair Comparisons & Summaries

> One thing to note when comparing these two PEPs: the reference implementations do not do the same thing. One assumes you've validated the table already and converts it into a list of strings; the other consists almost entirely of validating the strings. The equivalent of the first is something like this: <8-line function>.

> Each of these benefits (save the "secondary validation", which doesn't seem specific to this format) only applies to the parts where the DSL is encoded in TOML syntax. The version spec and markers — two of the more important parts — are no easier.

> Technically build tools don't need to read `pyproject.toml`… build tools already need to *write* METADATA files, but they don't need to *write* `pyproject.toml`, just read it. So I think this argument actually cuts against `pyproject.toml`.

> I don't think it's fair to say "they're moving to the build tool" when my point is *they are not moving there*.

## Accuracy

**Adjacent standards that don't match**
> Unfortunately RFC 3339 is *not* a perfect match for `fromisoformat`, since it requires a time zone, a requirement we most certainly do not have. It also doesn't cover some things `isoformat()` allows, such as sub-minute offsets, and it doesn't support commas as a fractional separator — which, unfortunately, the `logging` module's default format uses.

> You are critically missing at least section 4.4, Unqualified local time — RFC 3339 is only suitable for *aware* datetimes and *requires* an offset.

**Tool and format behavior**
> I don't think this is right. `setuptools` does not allow you to use `requirements.txt` in a `setup.cfg` file, and there's a very clear distinction drawn between `install_requires` and `requirements.txt`.

> Just to add to this, if you look at the METADATA that is currently produced, it's not exactly a 1-1 mapping. The way extras are specified, for example, would be bonkers as an input format.

**Reference docs**
> This doesn't explain what these keywords *do*, and I also disagree with the idea that they "should not be used". `provides` and `obsoletes` are actually valid keywords; they translate to `Provides-Dist` and `Obsoletes-Dist`. It's true that `pip` does nothing with them, but that is very distinct from `requires`, which is actually deprecated. If these fields are included, explain what they do, possibly with a note that `pip` won't do anything with this metadata.

> I think we are not strictly using `mktime`, but the general thrust of this is still true, isn't it? It's also still true that naive instances represent local time, so we shouldn't be cutting that part out.

**Category errors**
> In my mind a "builtin" is one of the functions you don't have to import, like `str` or `print`, but I suspect the examples of functions with positional-only parameters in extension modules outnumber builtins. For example `math.log10`.

**Example code that doesn't illustrate the point**
> As it stands, you need to make a mental leap to realize why the original parameter name stops making sense. It's also confusing because the original example is a decorator class, and with decorator syntax it makes no sense to pass more than one function. Perhaps simplify to `def add_to_queue(item: QueueItem)` → `def add_to_queue(items: Union[QueueItem, List[QueueItem]])`, showing both versions with type hints.

**Complexity claims**
> I don't think this is any more true than the `try`/`except` case, no? It's not really more complexity than the current PEP unless you also have the part where implicit lazy is forced eager in `with` blocks.

## Docs-as-Code

> Can we leave this header in place with a link to the new keywords document? People are likely linking directly to some headers on this page, so I like to leave a stub in place pointing to the new location, at least for some time.

> Looking at the code, sometimes it uses one platform function and sometimes another, but overall I think it's probably too much detail for these docs anyway. I would instead write: "Naive instances are assumed to represent local time and this method relies on platform C functions to perform the conversion. Since `datetime` supports a wider range of values than the platform C functions on many platforms, this method may raise `OverflowError` or `OSError` for times far in the past or far in the future."

> I don't think we can just add this package to get the CI working, because presumably the actual deployment code doesn't include it, no? At the very least, this should be a separate change.

*(synthetic)*
> I'm guessing these links are relative to the current file rather than the repo root, so I think this needs to be `../CONTRIBUTING.md`. Probably worth adding even a stub target so we can validate the link before merging.

> Not sure the version is accurate here. Probably best to include it by reference anyway — find where it's specified and link to that.

## Consistency

> This part is a bit unclear to me. The earlier part of the paragraph mentions making backwards-incompatible changes, but this is talking about non-breaking changes.

## Anti-Examples
- ❌ "Consider adding metrics." → ✅ "Lay out a metric for these benefits and include baseline measurements."
- ❌ "Please verify accuracy." → ✅ "I don't think this is right, because…" plus the spec section, code, or gist.
- ❌ "This comparison may be unfair." → ✅ "The reference implementations don't do the same thing; the equivalent is: <code>."

## Owner-Move Shapes (synthetic, domain-neutral)

**Answering the doc's question**
> I don't think this scales with total signups. Support load usually tracks *active* accounts, which looks like about a third of that here, so this number is probably high.

**Computed, not requested**
> From the table, the top 3 of 20 categories are ~70% of the total. Going after those first gets most of the value.

**Break-even instead of a capture target**
> We don't know what fraction we can capture, but at the stated cost this pays for itself above ~8%. That's a much easier case to make than the 40% target. Also, is the "deferred" row real demand, or just a timing artifact?

**Doc vs. code-emitted guidance**
> The tool's error message tells people to pass `--fast --no-verify`, but this page says `--quick`. Even if they're equivalent, they'll drift apart. Could one point to the other?

**Mechanism accuracy**
> I don't think this fallback happens in general. IIUC only the CLI entry point does it, and the library API doesn't. Maybe say that and recommend the CLI?

**Exclusive source**
> If the patched build only lives on our index, I'd install just that package with our index as the only source, then install everything else normally. Then the version-suffix pin isn't needed.
