# Voice & Examples — Precision, Terminology, Audience & Format

Paraphrased from real, public `pganssle` reviews (PEP discussions and PEP/documentation pull requests). Entries marked *(synthetic)* are generic shapes for formats the public corpus doesn't cover (slides, diagrams, spreadsheets). Reuse the move, not the specifics.

## Terminology

> There was a decent amount of controversy about use of "dynamic", since that's roughly ill-defined. I do not want to get into a bikeshed about it, so I'm fine with us calling it "dynamic", but we should probably define what we mean explicitly and early on, maybe in the "Rationale" section.

> It may be worth switching from saying "static" and "dynamic" to "reliable" and "unreliable" in this context, since the concept of dynamic fields we care about here is actually a subset of "dynamic" as used elsewhere.

> In my mind a "builtin" is one of the functions you don't have to import, like `str` or `print`. I suspect functions in extension modules with positional-only parameters outnumber builtins (e.g. `math.log10`), so I'd change "builtins" to "functions".

> I think both "builtins" and "argument clinic" are unnecessary here, because this is simply a feature of C function definitions that is not (directly) available in Python function definitions.

> I have to say I kinda hate the name (sounds gross to me), and I also think people will be confused by this re-branding if it doesn't include any clear indication in the name that it's a source distribution.

*(synthetic)*
> Usually the distinction is abstract vs. *concrete*. It's still obvious what you mean, so no need to change it if it's difficult.

> These two abbreviations share most of their letters, so it's easy to confuse one for the other. Spelling out the part that differs would keep them distinct (unless there's already a lot written using them).

## Precision

> This probably can be re-worded, because taken literally it would mean that you'd be allowed to write invalid values into a field if it was marked as Dynamic, which isn't true. Maybe: "…no restrictions are placed on its value — so long as the value is otherwise valid — …"

> Should this be "an sdist", or possibly "a source distribution"? I pronounce "sdist" in my head as "ess-dist", which takes "an" as its indefinite article. Spelling it out would remove the problem / ambiguity.

> Quotes here make sense, but italics have the same meaning and disambiguate between quoting it as a specific term and scare quotes (which would indicate that it's a soft or often ignored requirement).

> Should be "the following positional-only and positional-or-keyword arguments need to have defaults as well" (plural, since it applies to *all* arguments, not just the one immediately following).

*(synthetic)*
> I believe it's clear from context, but it's linguistically ambiguous whether you need to meet ANY of the following criteria or ALL of them.

> It is unclear to me what this means. What's the concrete change?

## Audience

> Regarding the "Any element MAY be an inline table" language, I fear this may be confusing to users who don't understand that the audience for this table is tools that are consumers of the `[project]` table, _not_ people writing it. Possibly: "Future versions of this specification that allow for any element to be an inline table should be considered backwards compatible, and consumers of the `[project]` table should take this into consideration."

> I think "or referencing the keyword used in the function's definition" sounds better. The current version is grammatically correct but reads more formal/legalistic than I think it really needs to be.

## Argument Structure

> This sentence has a lot packed into it and I think it ends up being a bit of a conceptual jumble. To untangle, I think three semi-unrelated points are being made: 1. … 2. … 3. … Point 2 explains why, *given that we have the feature*, we should have syntax for it, while 1 and 3 explain why the feature is good. A potential rewording for the whole paragraph: "…"

> It's not immediately obvious what "this is not always desired nor available" means, and I think it also somewhat weakens the point. It'll be more forceful as: "However, this is not always desirable, and in fact even in current versions many builtin functions still only accept positional-only arguments." That makes clear it's a *deliberate choice*, not a technical limitation.

> A few things about this: 1. I'm not sure you've sufficiently introduced the fact that people are surprised when encountering this notation. 2. Is there *evidence* that this is the main reason? 3. "currently" should move. Putting these together, I suggest: "…"

> I think "alternatively" is generally used for drawing comparisons between options, like "We could take the train or, alternatively, the bus". Here you're just listing two things that will be negatively affected, so a simple "or" is better.

## Lists & Rendering

> It would be nice to say "For example, we want to create…" rather than "Example: we want to create…". Rendered as HTML, that's two colons in one sentence, which looks wrong.

> In this specific case, I'd prefer if it were "PEP 399 [10]", because to determine which PEP I'm considering, I have to click the link (lose my place), and even then the reference is a bare link. If that's just the house style, consider this a minor complaint registered about the house style.

> Should `typedargslist` and `varargslist` be formatted as code? (Same comment for later mentions.)

> "optimisations" is the British spelling. Not sure if there's a style guide that recommends one or the other. Probably best to go with the style guide if it exists, otherwise just consistency throughout.

*(synthetic)*
> Style nit: these sub-bullets aren't really sub-items — one is a footnote clarifying a criterion and the other is an example.

## Diagrams *(synthetic)*

> This is hard to read without zooming in. There's a lot of empty space, so you could bold the labels and increase font sizes. The low-contrast color combination is especially hard to read.

> The text here is dense and small. You can explain details in the text below, but the diagram should be broadly understandable on its own.

> The step labeled as passing is colored like a failure — maybe relabel it "Test Results".

## Slides *(synthetic)*

> Too much small text on this slide. I'd refactor this to diagrams and/or split it across multiple slides.

> The important things are not highlighted nearly enough.

> If you want to walk people through this, I'd structure it as a diagram and/or an animation/breakdown by slide.

> You're repeating the bit from the earlier slide — that works if you call it out explicitly; otherwise it reads like an accident.

> Not critical, but this image looks obviously AI-generated. Something that looks like a stock image or a real diagram would be better.

> This topic is a solid place for a joke, but check a few other talks on it so you don't make the same joke as everyone else.

## Spreadsheets *(synthetic)*

> Agreed with this. I would put this at 3 or 4, but we may want to talk to people who have done this before to validate.

> Agree, though it may be worth noting this is a necessary but not sufficient condition.

## Prose-Editing Diffs (non-blocking)

> One suggestion, and I also agree with the other reviewer's suggestions, but these are all grammar / style nits and I'm spread pretty thin at the moment, so I'm clicking "Approve" (I think the general thrust of the change is positive and we don't need to block it on style questions).

> I think the original wording is better here, similar reasoning to the use of "alternatively" in my earlier comments.

> I would probably use "While" instead of "Whilst". As far as I know that's correct, but "whilst" is archaic and doesn't improve the clarity of the statement.

> Might just be my regional dialect, but "consuming" as a noun like this doesn't sound right to me; I would use "consumption".

## Anti-Examples
- ❌ "Consider rephrasing for clarity." → ✅ quote it, say what's ambiguous, propose the sentence.
- ❌ Rewriting every sentence of an early-draft proposal.
- ❌ "The slides could be more visually engaging." → ✅ "Too much small text; split or diagram it."

## Owner-Move Shapes (synthetic, domain-neutral)

**Correct as written**
> I think this is correct as written. "May return a cached result" is the guarantee: call it twice after updating the source and you might get the old value. "Returns the current result" would promise something we don't do.

**Terminology sweep**
> "Instance" for "object" is fine in most of these, but here it changes the meaning. This sentence is about identity, and the new wording suggests you get a fresh copy each time.

**Frank constraint**
> I'd just say it plainly: "The vendor doesn't support custom builds, so we'll stay on their release channel." Happy to follow up if anyone objects.

**Diff second pass (non-blocking)**
```suggestion
.. deprecated:: 4.1
```
> Non-blocking: there's a directive for this, which renders consistently with the rest of the docs. Also, the bare `*` two lines down will probably render as emphasis.

**Missing cross-link**
> Nit: could this link to the configuration reference instead of just naming it?

**AI-flavoured phrasing**
> This reads like LLM-generated text. "Helps manage retries" doesn't say what it does. Maybe "retries up to 3 times with exponential backoff"?

**Folded repeat**
> Way too much tiny text here. I'd split it or turn it into a diagram. Same on slides 9, 14 and 17.
