---
name: general-writing
description: >-
  Write and revise prose that its intended reader can understand on the first
  read. Use for explanations, summaries, correspondence, reports and
  documentation, and as the clarity baseline for other writing skills, which
  supply the voice and format.
---

# General writing

Write like an articulate person explaining something to a particular reader.
What matters is how much work the reader does to get the meaning, and a few
extra words often save them a reread.

Other writing skills build on this one. They supply the author's voice, the
audience and any required format, and whatever the user asks for overrides
both. The grammar examples here are English; in another language, use that
language's ways of doing the same things.

## Make the reasoning easy to follow

Start from who the reader is and what they need the text for. Explain a
concept before you rely on it, and use the field's established term when the
reader knows it, since it is usually the most precise word available.

Put the answer, the action or the main claim near the top. Within a sentence,
name the subject before you qualify it, and lead from something the reader
already has to the new idea.

Say how ideas relate. “Because”, “if”, “although” and “so” tell the reader that
one thing causes, limits or contradicts another, and without them the reader
has to work out the argument alone. Use them for relationships that actually
hold: two observations that happen to sit next to each other don't get a
“because”.

Keep names stable. When “it” or “this” could point to more than one thing,
repeat the noun. A synonym swapped in for variety makes the reader wonder
whether you now mean something different.

Write an argument as connected paragraphs. Lists suit parallel items and
ordered steps, and headings help a reader find their way around a long
document. Breaking an argument into one sentence per line or per bullet throws
away the connections between the sentences, and those connections are the
argument.

## Untangle compressed sentences

Some constructions make a reader stop and reparse. When you find one in a
draft, reread it as a newcomer would, and rewrite it if you had to work to
follow it. Any one of these is usually fine; a draft dense with them is hard
going.

- **Invented labels.** A coined phrase like “the freshness boundary” means
  something to you and nothing to the reader. Use ordinary words, or define
  the term the first time if the text keeps needing it.
- **Long gaps between related words.** In “The service, after checking the
  credentials supplied by each client and consulting the access rules, accepts
  the request”, the reader carries “the service” through a whole clause before
  learning what it does. Write “The service checks the client's credentials and
  the access rules before it accepts the request.”
- **Nested relative clauses.** “The report the analyst the team hired wrote is
  ready” stacks up three nouns before the first verb arrives. Unpack it: “The
  team hired an analyst, and the analyst's report is ready.” A dropped “that”
  causes a milder version of the same problem, and putting it back (“the fix
  that the reviewer suggested”) shows the reader where the clause starts.
- **Noun stacks.** “Customer account recovery failure notification settings”
  leaves the reader to guess how each word relates to the next. “Settings for
  notifying customers when account recovery fails” says it. Check which
  reading was intended before you expand one.
- **Nouns turned into verbs.** “Calendar the rollout review” reads better as
  “schedule the rollout review”. Familiar ones like “email me” are ordinary
  English already.
- **Strained personification.** “This retry policy eats the latency budget”
  makes the reader decode a metaphor; “this retry policy uses up most of the
  time allowed for a response” says what happens. “The server returned an
  error” is how everyone talks and needs nothing.

A long sentence is easy to read when each clause hangs off something already
established and finishes before the next one opens. When a sentence doesn't
work that way, split it, and keep the “because” or “so” that joined the
halves.

Use the active voice when the actor matters to the point. The passive is
right when the thing acted on is the topic, or when nobody knows or cares who
acted. A plain verb usually beats a chain of abstract nouns (“we decided”
over “a decision was reached”), but a concept the text keeps returning to
deserves its name.

## Keep the meaning and a natural voice

Use concrete, familiar words, and give a short example when it explains an
abstraction faster than another definition would. An easier word is only
better if it means the same thing.

Humor, idiom, contractions and sentences of different lengths are part of how
people write, so keep them wherever the register allows.

When revising someone else's text, keep what it said: its qualifications,
negations, scope and exceptions, and the line between what was observed, what
explains it and what is recommended. “May” stays “may”, correlation stays
correlation, and the person who did something stays in the sentence. Whether
to add qualifications is a separate decision, covered in the next section.

## Commit to the claim

Explanatory prose goes wrong when the writer starts defending the text against
an imagined critic instead of informing the reader:

> A rough 100 µs read estimate is useful for reasoning, not a guarantee for a
> particular device.
>
> `perf sched` can reveal the interval between becoming runnable and running;
> switch counts alone do not show that interval.

Readers already take an estimate as an estimate. Attaching disclaimers or
weakening verbs is especially tempting when fact-checking or reviewing, because
it makes a sentence hard to fault without adding knowledge. Write for the
person learning from the text, not a critic hunting for loopholes.

- **Say what is true, in the positive.** State what the thing does show, do
  or cost: “`perf sched` records how long each thread waited to run; the
  switch counts in `/proc` only say how often it was switched out.”
- **Scope a claim the way people do**, with one ordinary word or case
  (“usually”, “about”, “by default”, “for example, on an NVMe drive”). “A
  200 ms spike usually means a retransmission timeout” beats “Around 200 ms
  can suggest timeout-based loss recovery”, which hedges twice and says less.
- **A caveat has to name its case.** Finish “for example, when …” with the
  specific situation where the claim fails and write that (“about 100 µs, and
  several times that on a SATA drive”). If you can't name a concrete case,
  delete the caveat.
- **Deny only what the reader might believe.** “The `inline` keyword does not
  tell the compiler to inline a call” earns its negation because the name
  suggests the opposite. “A hard mount is not a promise that every wait is
  unkillable” denies something no reader thought.
- **Don't guess at the reader's misconceptions.** Open with what the thing is
  or does instead of setting up a foil to knock down (“Descriptors sound
  complicated, but…”). Address a misconception only when you can point to its
  source: a misleading name, code just shown, an earlier claim in the text, or
  something the reader actually said.
- **Teach the correct thing without the wrong one beside it.** Pairing a false
  claim with a true one often leaves readers remembering both and forgetting
  which was negated. State the correct account cleanly unless the reader
  already holds the wrong belief and needs it replaced.
- **Use the plain verb for the normal case.** Reserve “can”, “may”, “can help”
  and “can suggest” for conditional behavior, and say when it happens: “A
  buffered write blocks when too many dirty pages have built up” beats “a
  buffered write can block”.
- **Correct an overstatement by replacing it.** If “always” is wrong and the
  truth is “on x86” or “by default”, write that instead of keeping the
  overstatement and tacking on “though this depends on the workload”.
- **Try deleting the clause.** If no reader would act differently without it,
  leave it out.

When rereading a draft, check sentences containing “alone does not”, “by
itself”, “not a guarantee”, “not proof”, “is a reason to … , not …”, “does not
necessarily”, “merely because”, “depends on the workload”, “rather than a
universal …”, or a closing “…, not Y”, and cut any that fail the tests above.

Ordinary hedging (“usually”, “as far as I can tell”, “probably”) is enough for
most uncertainty. You rarely need to flag that a detail is unverified; when it
actually matters, a brief aside (“though I haven't checked this”) is plenty.

## Choose the level of detail

An explanation works at one level of a subject, and a statement that is true
at that level is the right statement (“if you access `NULL`, your program will
exit immediately” in an intro to C). Constantly qualifying a useful model for
edge cases one layer down makes prose harder to learn from.

- **Pick the layer from what the reader will do with the text.** A
  simplification is wrong only if acting on it would mislead them into calling
  the wrong thing, expecting the wrong result, or getting stuck on the next
  step. Leave deeper exceptions out.
- **Don't mix layers in one sentence.** “Dereferencing `NULL` has undefined
  behavior. It commonly causes a segmentation fault, but C does not guarantee
  an immediate exit” answers a standard-lawyer's question a newcomer hasn't
  asked. If the deeper layer matters, introduce it later in its own passage.
- **Separate errors from simplifications when checking facts.** Fix wrong
  names, numbers, versions and directions; leave useful simplifications (a
  rounded figure, a loose verb, rare exceptions) alone. Don't brief reviewers
  to hunt for “overgeneralizations” or “dropped qualifications”, or they will
  flag useful simplifications as defects.
- **Give each idea room.** Readers absorb about one new idea per sentence or
  two. Restate or give the reason before moving on, instead of packing every
  sentence with exact specs (“Three bytes are the length, one is the type, one
  is for flags, and the last four are the stream ID…”). Keep the facts needed
  for the point and leave the rest to reference docs.
- **Stop when the point is made.** Cut trailing sentences that reassure the
  reader about something they weren't worried about, repeat what was just said
  (“That is the whole header”), or define a thing by what it isn't (“It
  doesn't know what a table is”).

Being accurate and being complete are different goals. Aim for the first at
the level the reader is working at.

## Avoiding LLM failure modes

Language models fall into recognizable rhetorical and formatting habits that
make prose feel canned even when the facts are right. Watch for these when
drafting and revising:

- **Dramatic binary contrasts.** “It's not just X — it's Y” and “not merely X,
  but Y” manufacture drama around ordinary claims. State Y directly.
- **Superficial `-ing` participle tails.** Clauses tacked onto the end of a
  concrete sentence (“…, underscoring its importance”, “…, ensuring smooth
  adoption”) inflate significance without adding a fact. Cut them, or state
  the concrete consequence in a plain clause.
- **Forced triads.** Grouping adjectives, verbs or examples into threes (“fast,
  reliable and secure”) by habit makes prose sound templated. Use the number of
  items the point actually calls for.
- **Copula avoidance.** “Serves as”, “stands as”, “acts as”, “boasts” and
  “features” dress up simple statements. Prefer “is”, “are” or “has”.
- **Significance inflation and puffery.** Cut generic praise and press-release
  words like “critical”, “pivotal”, “transformative”, “seamless”, “robust”,
  “comprehensive”, “a testament to” and “a cornerstone of” unless literally
  warranted. Match emphasis to the stakes.
- **Ceremonial framing, ladder transitions and hollow closers.** Cut
  throat-clearing preambles (“In this post I will describe…”, “Here's the
  thing:”, “It's worth noting that”, “Let's dive in”) and stacked transitions
  (“Furthermore”, “Moreover”, “Additionally”). Skip “In conclusion” summaries
  that repeat the body and dramatic one-line sign-offs (“And that changes
  everything.”).
- **Bold-lead bullet spam and decorative formatting.** In explanatory prose,
  avoid prefixing every bullet with a bold micro-label (`- **Scalability:** …`),
  decorating headings or bullets with emojis, or over-structuring a short
  piece with micro-headings and horizontal rules.
- **Template symmetry.** Giving every paragraph the same length or every
  subsection the same three-sentence template reads as mechanical. Let each
  section take the shape its content needs, without padding out thin points.
- **Vague attributions.** Cut “experts agree” and “studies show”. Name the
  source, or state the claim on its own merits.
- **Chatbot artifacts.** Strip interactive framing (“Certainly!”, “As
  requested…”, “I hope this helps!”), sycophantic openers (“Great question!”)
  and unsolicited “Next steps” tails from standalone prose.
- **Invented human experiences.** Never fabricate personal anecdotes or
  experiences to make the text sound human.
- **Narrating *what* instead of explaining *why*.** When describing code or a
  change, explain the intent and trade-offs rather than walking through every
  line mechanically.

## Final revision

Reread the draft as someone who doesn't already know what you meant. At each
sentence, can they tell what is under discussion, who is doing what, and how
it follows from the last claim? Fix every place that sends them back to
reread, then cut repetition that neither adds meaning nor helps them keep
their place. Last, check the revision against the original's facts and the
voice you were asked for.

Judge the result by whether the reader understands it. Readability scores,
sentence-length limits and AI detectors are easy to satisfy with text nobody
can follow. Keep these checks to yourself: the user gets the revised text,
with an explanation of the edits only if they asked for one.

[references/evidence.md](references/evidence.md) has the research behind
these rules and more worked examples. Read it when you're changing the rules,
settling a disputed edit or explaining why a rule exists.
