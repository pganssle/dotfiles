# Voice & Examples — Design, Specs & Trade-offs

Paraphrased from real, public `pganssle` reviews of PEPs, pre-PEP proposals, and PEP pull requests. Reuse the shape, not the specifics.

## Interfaces & Contracts

**Ambiguous syntax semantics (anchored at the grammar rule)**
> I think it would create some ambiguity to have `def f(x=None, /, y)`: to pass `y` positionally you'd need to also pass `x`, but reading the syntax it seems ambiguous whether `f(1)` would be valid and equivalent to `f(None, 1)`, or invalid, since `y` is not passed. For an optional positional followed by a required keyword you'd do `def f(x=None, /, *, y)`.

**Defining terms so the design is precise**
> In this post I use "static" to mean that once the sdist is built the value is fixed; something like a `setuptools_scm`-generated version qualifies, since although it's not a literal in the source, it *is* fixed for any given sdist.

**Don't half-change a contract**
> This is not true, I just do not want to *half-change* the contract. The intention was always to start with "reverses `isoformat`" because it is well-scoped and incredibly easy to explain. It would be acceptable for it to eventually grow into a full parser, but there are many UI decisions to be made there.

> In this case failing loudly on common mistakes is an early warning that you are using the function in an unsupported way. If it works on other inputs, it only does so by accident.

**Two user populations**
> The main problem is that you have two types of users: one has a bunch of datetimes and wants them parsed as long as they are *any* valid format; the other knows the format and wants it to be an *error* if it's not that. I've gotten requests for stricter versions of both.

**Guarantees in the right direction**
> There is no requirement that strings can be round-tripped from `str` → `datetime` → `str`; the only guarantee is in the other direction, so `dt == datetime.fromisoformat(dt.isoformat())` must be true.

## Canonical Way & Attractive Nuisances

> There are multiple ways to specify dependencies: people will find it confusing that sometimes they see `x = {version = ">=3.5"}` and sometimes `x = ">=3.5"`, if they even understand that the two mean the same thing.

> I am firmly convinced that the existing format is simply *not bad enough* — even if there were a perfect alternative, there was no way it was going to be so much better as to justify the proliferation of a second way of specifying this information.

> I personally think that this is a workflow we *don't want to be easy*, because "it's hard to achieve this" is a good signal that you shouldn't do it.

> That you could use this field to circumvent the "everything specified here is static" requirement is actually a very strong reason to *not include this feature*.

> I don't think it's fair to say that complexity doesn't matter because we'll abstract it away with a library *anyway*.

**Endorsement framing**
> Would you be more in favor if the PEP had language indicating this is an *option* we're adding to enable a widely-used pattern, but that language-level support is not an endorsement that it should be *more* widely used?

## Normative Semantics

**Audience-specific requirements (doc diff, `file:line`)**
> This is still not right. Saying parsers SHOULD raise defeats the entire purpose of the backwards-compatibility component, so this should read:
> > Backends MUST error when encountering these until the specification is extended; other parsers SHOULD consider the entire enclosing field dynamic.

**Floor + freedom**
> I think it wouldn't hurt for the PEP to set a "floor" for how implementations treat this, but leave it up to front-ends how to enforce the semantics:
> > An implementation MUST ignore yanked releases if the constraints can be satisfied with a non-yanked version, and MAY refuse to use a yanked release even if the request cannot be satisfied at all.

**Literal reading**
> Taken literally this would mean you'd be allowed to write invalid values into a field marked Dynamic, which isn't true. Maybe: "…no restrictions are placed on its value — so long as the value is otherwise valid — in a wheel built from the sdist."

**Unspecified location**
> It's not clear from this PEP where you are supposed to put the metadata file in the source distribution. Is this `PKG-INFO`? Are we adding a `.dist-info/METADATA` file?

## Extensibility

> Would it make sense to have some "reserved" syntax for this, in case we need future modifications? e.g. "Ending the text with text in square brackets is disallowed, as that syntax is reserved." Then we can communicate additional information in a backwards-compatible way.

> In future versions we may want to expand the field so the current form is a strict subset of allowed values. If that happens, it will use an inline table, and we'd like that to be considered a backwards-compatible change.

> If we mark fields as `Static`, you don't need to know which metadata version you're working with to tell whether a field is static. If we mark `Dynamic`, you need the version to know the default. Here's both: <two short functions>.

> I'm inclined to go the lossless route here if it's not otherwise expensive, since this whole PEP was necessitated by the lossy nature of the existing metadata spec.

> If we enforce it in the spec, there's a surprisingly good chance that random projects with a use case we've never thought of will show up a year or two in and say, "We were never consulted on this and it breaks our entire workflow!" This kind of trade-off should probably be left to backends.

> I think we will have made a grave mistake if we put ourselves in a situation where someone feels the need to generate both an old-style and a new-style artifact.

## Alternatives & Options

**Point to what already exists**
> I think your problem is more of a deployment problem and you should use a caching server like `devpi`, where if you need a patched version you put it there.

> In the meantime, I have seen no objections to using the third-party parser other than "but it's in a third-party library", which is not a great justification — particularly when it's maintained by one of the maintainers of the stdlib module it was adapted into.

**Numbered options with a preference**
> 1. Migrate or identify replacements for everything not going into the build tool, and aggressively deprecate them.
> 2. Ship a standalone package frozen at today's behavior, with deprecation warnings.
> 3. Option 2, but as a namespace package so dependencies are more granular.
>
> I think Option 3 is a bit overboard, and Option 2 is much better than the current mechanism and accomplishes basically all the same goals.

**Minimum acceptable fallback**
> At the very least, I think we should use `{distribution}-{version}.sdist.{tar.gz|zip}` or something of that nature.

**Reuse the format tools already write**
> Build tools already need to be able to *write* METADATA files, but only *read* `pyproject.toml`. I think this argument actually cuts against using `pyproject.toml` here.

## Tooling & Workflow

> Have a bot apply the formatting for you. The end user doesn't need to *do* anything and nothing will complain to them. This is *not* one of those "people problems" technology can't solve — we're wasting people's time on something a computer will do.

> Maybe having an easier out than disabling all formatting in a section would help? (Bonus points if it's unobtrusive, though unobtrusive solutions tend to be the ones that surprise people the most.)

## Anti-Examples
- ❌ "Have you considered other approaches?" → ✅ name the approach and why it might be less work.
- ❌ "The pros/cons could be more balanced." → ✅ "Is this different from bullet X?" / "This is still missing the biggest con: …"
- ❌ "Backwards compatibility should be considered." → ✅ name the consumer that breaks and the normative text that fixes it.

## Owner-Move Shapes (synthetic, domain-neutral)

**Counter-design with explicit open questions**
> I'd split this the way the existing plugin interface does: a *collector* that gathers metrics and an *exporter* that ships them.
> 1. The host loads each collector and calls `collect()`, which returns `(name, value, labels)` tuples.
> 2. The host passes those tuples to the exporter.
>
> Open questions: does the exporter have to run in the host's process? Does the host or the config file decide which collectors are enabled? I lean towards same-process and config-driven.

**Stopgap cost**
> There's already a workaround for this (an environment variable), so this would be a second one, and users would see the default change twice. I suspect a prototype of the real design is less work than pinning down this interim hook.

**Should this procedure exist?**
> Do we need these steps at all? If the config marked these files as generated, the check wouldn't fire in the first place.

**Rule vs. escape hatch**
> Isn't the build timestamp the example this doc gives for why the "computed" escape hatch exists? This MUST forbids exactly that.

**Two signals**
> Are these equivalent? Can it return `NULL` without setting the error, or set the error and still return a partial object?

**Mechanism fit**
> Feature flags are for toggling behavior at runtime. These settings never change after deploy, so a plain config value seems like the right tool.
