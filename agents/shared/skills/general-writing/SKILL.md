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

Explanatory prose goes wrong in a recognizable way when the writer starts
defending the text instead of informing the reader. The symptom is a clause
that denies something nobody claimed:

> A rough 100 µs read estimate is useful for reasoning, not a guarantee for a
> particular device.
>
> A spike's duration can suggest where to investigate. These timings are
> clues, not diagnoses.
>
> `perf sched` can reveal the interval between becoming runnable and running;
> switch counts alone do not show that interval.
>
> If the queue fills, the hot path must wait, reject work or drop something;
> a queue alone does not remove that decision.

Each of these answers an imagined critic. The actual reader already takes an
estimate as an estimate and a rule of thumb as a rule of thumb. As one reader
put it about the first example: “No one takes your stuff as a contract. Look
how humans use ‘for example’ and other specificity signals instead.” The
clause tells that reader nothing, and a page of them reads as defensive.

The habit is strongest when the task is to fact-check, to review, or to
“avoid overclaiming”. Attaching a disclaimer or weakening a verb is the
cheapest way to make a sentence impossible to fault, and it needs no knowledge
of the subject. Write for the person learning from the text. A reviewer
hunting for errors is a different reader, and the text is for the first one.

- **Say what is true, in the positive.** State what the thing does show, do
  or cost. “`perf sched` records how long each thread waited to run; the
  switch counts in `/proc` only say how often it was switched out.” “Decide
  what the hot path does when the queue fills: wait, reject or drop.”
- **Scope a claim the way people do**, with one ordinary word or one case:
  “usually”, “about”, “by default”, “on most servers”, “for example, on an
  NVMe drive”. “A 200 ms spike usually means a retransmission timeout” is
  committed and honest. “Around 200 ms can suggest timeout-based loss
  recovery” hedges twice and says less.
- **A caveat has to name its case.** Before writing one, finish the sentence
  “for example, when …” with the specific situation in which the claim fails
  and what happens then. If you can, write that: “about 100 µs, and several
  times that on a SATA drive”. If you can't name the case, you have nothing
  to tell the reader. Delete the caveat, or go and find the case.
- **Deny only what the reader might believe.** “The `inline` keyword does not
  tell the compiler to inline a call” earns its negation, because the name
  suggests the opposite. “A hard mount is not a promise that every wait is
  unkillable” denies something no reader thought. Ask whether the term or
  the preceding text really invites the belief.
- **Don't guess at the reader's misconceptions.** A writer who sets up a
  wrong idea in order to knock it down (“Descriptors sound complicated, but
  you've been using them all along”, “Python doesn't go straight to the file
  system”) is predicting what the reader believes, and language models
  predict this badly. One reader described the results as falling between
  “A chicken is a bird, not a reptile” (it would never have occurred to
  them) and “The interference is at 45 Hz, not at 57 Hz as you may have
  suspected” (they had never thought about it enough to suspect anything).
  The foil is there to give the sentence a contrast to push against, and the
  reader can tell. Open with what the thing is or does. Address a
  misconception only when you can point to its source: a misleading name,
  the code the reader has just been shown, a claim earlier in the same
  text, or something the reader actually said.
- **Teach the correct thing without the wrong one beside it.** A false
  statement paired with a true one costs more than the words. People tend
  to remember both statements and store which one was true separately, and
  that tag fades faster than the statements do. Weeks later the reader
  recalls two opposite claims and has to guess, and the familiar-sounding
  wrong one is easy to pick. For a reader who never held the wrong belief,
  the text has introduced it. Spend the words on the correct account in
  enough detail that it stands alone. The exception is the same as above: a
  reader who demonstrably already holds the wrong belief needs it named so
  they can replace it.
- **Use the plain verb for the normal case.** “Can”, “may”, “can help” and
  “can suggest” are for things that happen some of the time, and the sentence
  should then say when. “A buffered write blocks when too many dirty pages
  have built up” is better than “a buffered write can block”.
- **Correct an overstatement by replacing it.** If “always” is wrong and the
  truth is “on x86” or “by default”, write that. Keeping the overstatement
  and attaching “though this depends on the workload” corrects nothing, and
  neither does ending each paragraph by telling the reader to measure.
- **Try deleting the clause.** If no reader would act differently without
  it, leave it deleted.

When rereading a draft, look again at any sentence containing “alone does
not”, “by itself”, “not a guarantee”, “not proof”, “is a reason to … , not
…”, “does not necessarily”, “merely because”, “depends on the workload”,
“rather than a universal …”, or a closing “…, not Y”. These phrasings often
introduce such a clause. Apply the tests above to each one and keep those
that pass.

Ordinary hedging (“usually”, “as far as I can tell”, “probably”) is enough for
most uncertainty. You rarely need to flag that a detail is unverified; when it
actually matters, a brief aside (“though I haven't checked this”) is plenty.

## Choose the level of detail

An explanation works at one level of a subject, and a statement that is true
at that level is the right statement. “The Earth goes around the Sun” is how
to think about the solar system until the reader needs barycenters. The same
goes for “if you access `NULL`, your program will exit immediately” in an
introduction to C. Both are wrong one layer down, and so is the layer below
that. As one reader put it: “Truth comes in layers. All models are wrong,
but some are useful... Being constantly reminded that there's some pedantic
reason that something might not be completely 100% accurate is not good
writing or good pedagogy.”

- **Pick the layer from what the reader will do with the text.** A
  simplification is wrong for this reader only if acting on it would mislead
  them: they would call the wrong function, expect the wrong result, or
  build the next idea on it and get stuck. If the exception only shows up a
  layer further down than the text goes, leave it out.
- **Don't mix layers in one sentence.** “Dereferencing `NULL` has undefined
  behavior. It commonly causes a segmentation fault, but C does not
  guarantee an immediate exit” gives the newcomer the standard-lawyer's
  answer to a question they haven't asked. If the deeper layer matters, it
  gets its own passage later, introduced as the next thing to learn.
- **Separate errors from simplifications when checking facts.** A wrong
  name, number, version or direction is an error and gets fixed. A loose
  verb, a rounded figure, or an “all” that has two exceptions nobody meets
  is a simplification. Fixing those makes the text more defensible and
  harder to learn from. The same care applies when briefing a reviewer:
  asked to find “overgeneralizations” or “dropped qualifications”, a
  reviewer will report every useful simplification as a defect.
- **Give each idea room.** A reader absorbs about one new idea per sentence
  or two. Human writers restate, give the reason, and move on: “Because the
  garbage collection algorithm is a lot more complicated than the reference
  counter, it doesn't happen all the time. If it did, then it would consume
  a vast amount of CPU resources.” That is one idea in two sentences with no
  numbers, and it is easy to read. A paragraph in which every sentence
  carries a new exact fact (“Three bytes are the length, one is the type,
  one is for flags, and the last four are the stream ID with the top bit
  unused”) is correct and hard to digest. Keep the facts the reader needs
  for the point being made and leave the rest to the reference
  documentation.
- **Stop when the point is made.** Don't end on a sentence that reassures
  the reader about something they weren't worried about (“Python calls still
  keep their frames and recursion behavior”), a flat summary of what was
  just said (“That is the whole header”), or a definition by what the thing
  isn't (“It doesn't know what a table is”). These are the same defensive
  habit as the clauses in the previous section, moved to the end of the
  paragraph.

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
