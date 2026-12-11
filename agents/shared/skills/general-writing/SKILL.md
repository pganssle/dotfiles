---
name: general-writing
description: >-
  Write and revise clear, natural prose that an intended reader can understand
  on the first pass. Use for explanations, summaries, correspondence, reports,
  and documentation, and as the clarity baseline for other writing skills.
  Preserve the requested voice, technical precision, and genre.
---

# General writing

Write like an articulate person explaining something to a particular reader.
Optimize for the reader's effort to understand the meaning, not minimum word
count. A few extra words can save a reread.

Use this as a shared baseline. A specialized skill supplies the author's voice,
language conventions, audience, and required format; explicit user choices take
precedence. The grammatical examples below concern English. For other languages,
apply the comprehension goals using that language's conventions.

## Make the reasoning easy to follow

- Infer the reader's knowledge and purpose from the task. Explain unfamiliar
  concepts before relying on them; retain established technical terms when they
  are the most precise and familiar wording for that reader.
- Put the answer, action, or main claim early. Introduce the subject before
  qualifying it. Usually connect familiar information to the next new idea.
- State relationships that matter: cause, condition, contrast, sequence, and
  consequence. Use words such as “because,” “if,” and “although” when they save
  the reader from reconstructing the argument. Do not invent causality to make
  two observations fit together.
- Keep names stable. Repeat a noun when “it,” “this,” or a decorative synonym
  would leave the referent unclear. Explain what “this” refers to when it could
  mean several preceding claims.
- Use connected paragraphs for developing an argument, lists for parallel items
  or ordered steps, and headings when they help navigation. Putting each
  sentence on its own line removes the connections between them.

## Check for expensive compression

Treat each of these as a prompt to reread the sentence. Fix ambiguity or
unnecessary effort, and leave an ordinary, readily understood expression alone.

| Feature | Revision requirement |
| --- | --- |
| Rare word combinations | Prefer familiar phrasing over invented labels. Explain a necessary new term. |
| Long syntactic dependencies | Keep subjects near their verbs and modifiers near what they modify. Move interrupting detail or make it a separate sentence. |
| Object relative clauses | If “the report the analyst the team hired wrote” needs rereading, unpack who did what. Adding “that” can help, but cannot repair every nested clause. |
| Omitted relative markers | Restore “that” or “which” when it helps the reader identify a clause boundary. Do not insert them mechanically into easy sentences. |
| Stacked nouns | Expand ambiguous noun chains with prepositions or clauses that name the relationship. Hyphens join the words without saying how they relate. |
| Nouns used as verbs | Replace unfamiliar conversions with an ordinary verb phrase. Familiar uses such as “email me” usually need no repair. |
| Inanimate subjects with animate verbs | Replace strained personification with the actual event or mechanism. Ordinary uses such as “the server returned an error” are clear and stay as they are. |

Prefer clauses that finish one relationship before opening another. A long
sentence can be easy to read when each new clause attaches to an established
idea. Splitting it is useful only if the resulting sentences preserve those
connections.

Use active voice when it makes agency clear. Use passive voice when the affected
thing is the topic or the actor is unknown or irrelevant. Preserve who did what
whenever that matters. Prefer a direct verb to a chain of abstract nouns, but
keep useful names for concepts.

## Preserve meaning and a natural voice

Choose concrete, familiar language without flattening the subject. Give a small
example when it resolves an abstraction more efficiently than another definition.
Do not replace a precise term with an easier word that means something different.

Cut ceremonial openings, generic praise, and repeated conclusions that add no
information. Let emphasis follow the actual stakes. Keep useful humor, idiom,
rhythm, and contractions when the requested register permits them; do not force
casualness or make every sentence the same length.

When revising existing text, preserve the qualifications, uncertainty, negation,
scope, and exceptions it already has. Adding new ones is a separate decision,
covered in the next section. Distinguish
observations from explanations and recommendations. A smoother sentence is not
an improvement if it changes “may” to “will,” hides the responsible actor, or
turns correlation into causation. Do not add invented experience to sound human.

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

Real uncertainty is a different matter. If you could not verify something,
or sources disagree, say so once, about that specific claim.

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

## Final revision

Read as someone who does not already know the intended meaning. At each point,
can that reader tell what is being discussed, who does what, and how the next
claim follows? Repair the spots that require backtracking, then remove repetition
that contributes neither meaning nor orientation. Check the revision against
the original facts and requested voice.

Do not optimize a readability score, impose a universal sentence-length limit,
or ban whole grammatical categories. The goal is comprehension, not passing as
human to a detector. Do not add a visible checklist to the user's requested
output unless they asked for an explanation of the edits.

For the research basis, caveats, and worked examples, consult
[references/evidence.md](references/evidence.md) when extending these rules,
evaluating a disputed edit, or explaining their rationale. Ordinary drafting
does not require loading the evidence file.
