# Evidence and editorial decisions

Literature checked on 2026-11-15. The rules in SKILL.md apply the findings
below to editing, and nobody has tested the skill as a whole on readers. The
examples in this file were written for it; none come from the studies.

## AI language and compression

Clark, Martin, and Mahowald (2026),
[Why is AI-generated language so hard to understand?](https://arxiv.org/html/2610.29162v1),
arXiv preprint, version 1.

The authors compare model output with human corpora and with round-trip
translations. They look at unusual word sequences, dependency length, object
relatives, noun stacks, denominal verbs, and inanimate subjects with verbs that
usually take animate ones. In a separate experiment, penalizing length made a
model prefer shorter constructions, and the preference carried over only a
little to constructions it wasn't trained on.

The study is in English, starts from a small set of conversation seeds,
matches genres loosely, finds the features automatically, and uses translation
as a stand-in for human writing. It counts how often each feature appears and
doesn't measure whether readers understood the text. That makes the features
a list of places to look, which is how SKILL.md uses them.

## Dependency length and interrupted clauses

Futrell, Mahowald, and Gibson (2015),
[Large-scale evidence of dependency length minimization in 37 languages](https://doi.org/10.1073/pnas.1502134112).
Across the languages studied, related words sit closer together than in
random reorderings of the same sentences. This is why SKILL.md asks about the
distance between related words and says nothing about sentence length.
A [published correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC4655573/)
credits earlier evidence for the same pattern, and
[A Reappraisal of Dependency Length Minimization as a Linguistic Universal](https://pmc.ncbi.nlm.nih.gov/articles/PMC9692064/)
(2022) finds that the cross-language result depends on which structural
properties the random baselines hold fixed. The skill treats it as a strong
tendency of human language.

Martinez, Mollica, and Gibson (2022),
[Poor writing, not specialized concepts, drives processing difficulty in legal language](https://scholarship.law.tamu.edu/facscholar/2400/).
In two experiments, readers recalled and understood legal excerpts worse when
they had difficult writing features, and center embedding hurt recall the
most. This is the most direct behavioral evidence here for moving
interruptions out of a clause. The texts were all legal.

Editorial application: get the main subject and verb together early. Keep all
of the legal or technical content, and move each qualification to a point
where the reader already knows what it qualifies.

## Helpful redundancy

Jaeger (2010),
[Redundancy and reduction: Speakers manage syntactic information density](https://sites.socsci.uci.edu/~rfutrell/readings/jaeger2010redundancy.pdf).
In spontaneous speech, people are more likely to say the optional “that” in a
complement clause (“I think that it broke”) when the clause carries more
information, after accounting for other production factors. The AI study's
examples are relative clauses, so carrying this over to them is an
extrapolation.

Editorial application: keep small grammatical cues like “that” where what
follows is unexpected or could be misparsed, and drop them where the
structure is already obvious from context.

## Connections between sentences

Van Silfhout, Evers-Vermeul, Mak, and Sanders (2014),
[Connectives and layout as processing signals](https://research-portal.uu.nl/en/publications/connectives-and-layout-as-processing-signals-how-textual-features/).
With secondary-school readers, connectives made texts easier to process,
especially in continuous layout, and putting each sentence on its own line
slowed reading. One sentence per line is the layout SKILL.md warns against;
lists of parallel items are a different thing and weren't tested.

[How Robust Is Discourse Processing for Native Readers?](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2022.822151/full)
(2022) found that adult native readers processed text well under its
connective manipulations. Connectives help most where a reader couldn't
easily infer the relationship.

Editorial application: add a connective where the intended reader might miss
the relationship. “Because” and “although” have to state a relationship that
holds, and a run of “furthermore” and “moreover” can't stand in for missing
reasoning.

## Vocabulary and judgments of fluency

Oppenheimer (2006),
[Consequences of erudite vernacular utilized irrespective of necessity: Problems with using long words needlessly](https://doi.org/10.1002/acp.1178).
Needlessly complex wording made readers rate the author as less intelligent,
and the effect ran through how easily they could read the text. The study
measured what readers thought of the writer; it didn't measure comprehension.

Editorial application: don't swap in an impressive word that adds no meaning.
Keep a specialized term when it's the efficient word for this audience, and
explain it when they need help.

## Worked revisions

SKILL.md has examples for each kind of compressed sentence. These two are
about connecting sentences:

| Draft | Revision | Note |
| --- | --- | --- |
| “The cache was empty. The request was slow.” | “The request was slow because the cache was empty.” | Only if you know the empty cache caused it. Otherwise the two observations stay separate. |
| “The request failed. This was unexpected.” | “The request failed, although we expected it to succeed.” | States the contrast and replaces the vague “this”. |

The rules about stable names, honest uncertainty, keeping scope and fitting
the genre come from editorial judgment. None of these studies tested them.

## Defensive caveats, misconceptions and layers

The rules in `Commit to the claim` and `Choose the level of detail` come from
editorial review of LLM technical explanations rather than controlled studies.
A few recurring reader observations behind them:

- **Defensive disclaimers:** Readers already treat an estimate as an estimate
  (“No one takes your stuff as a contract. Look how humans use ‘for example’
  and other specificity signals instead.”). Clauses like “These timings are
  clues, not diagnoses” or “a queue alone does not remove that decision”
  answer an imagined critic rather than informing the reader.
- **Guessed misconceptions:** Language models predict reader beliefs poorly,
  producing foils that fall between “A chicken is a bird, not a reptile” (it
  would never have occurred to the reader) and “The interference is at 45 Hz,
  not at 57 Hz as you may have suspected” (they never suspected anything).
- **Negation and memory:** Pairing a false statement with a true one tends to
  leave readers remembering both claims while forgetting the truth tag faster
  than the claims themselves, which can plant a misconception the reader never
  held.
- **Truth in layers:** “Truth comes in layers. All models are wrong, but some
  are useful... Being constantly reminded that there's some pedantic reason
  that something might not be completely 100% accurate is not good writing or
  good pedagogy.” (“The Earth goes around the Sun” works until the reader
  needs barycenters.)
- **Pacing:** Human writers restate and give the reason (“Because the garbage
  collection algorithm is a lot more complicated than the reference counter,
  it doesn't happen all the time. If it did, then it would consume a vast
  amount of CPU resources.”) rather than packing a new exact fact into every
  sentence.

## Evaluating future changes

Judge a draft by whether the intended reader can find the main claim, the
actors, the conditions and the reasoning without backtracking, and compare
its accuracy with the original. Test on passages that need repair and on
passages that are already clear, so that an evaluation catches needless
rewriting as well as missed problems.

Good test cases include a novice explanation, an expert technical note, an
ambiguous noun chain, a heavily nested sentence, a familiar metaphor, a text
with a deliberate voice, and a sentence whose uncertainty or exception has to
survive the edit. Where possible, check with a human reader. Feature counts,
word counts, readability grades and AI-detector scores are easy to improve
without making anything clearer.
