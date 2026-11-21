# Evidence and editorial decisions

Literature checked on 2026-11-15. This is a focused research foundation, not a
systematic review. The requirements are editorial applications of the findings;
the complete skill has not been experimentally validated. Examples below are
new illustrations, not quotations or stimuli from the studies.

## AI language and compression

Clark, Martin, and Mahowald (2026),
[Why is AI-generated language so hard to understand?](https://arxiv.org/html/2610.29162v1),
arXiv preprint, version 1.

The authors compare model output with human corpora and round-trip translations.
They examine unusual word sequences, dependency length, object relatives, noun
stacks, denominal verbs, and inanimate subjects with typically animate verbs.
Their separate length-penalty experiment produces preferences for shorter
constructions, with limited transfer to unrelated constructions.

Limits: English, few conversation seeds, imperfect genre matching, automated
feature identification, and translation as a proxy. The study does not directly
measure readers' comprehension of these outputs or establish the cause of
frontier models' styles. Frequency differences do not make individual instances
bad writing. Treat the features as prompts for inspection.

## Dependency length and interrupted clauses

Futrell, Mahowald, and Gibson (2015),
[Large-scale evidence of dependency length minimization in 37 languages](https://doi.org/10.1073/pnas.1502134112).
The corpus analysis finds shorter dependencies than its random baselines across
the languages studied. This supports inspecting the distance between related
words, rather than using sentence length alone as a measure of difficulty.
It is not an experiment establishing a universal maximum distance.

The [published correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC4655573/)
acknowledges earlier evidence. Also see
[A Reappraisal of Dependency Length Minimization as a Linguistic Universal](https://pmc.ncbi.nlm.nih.gov/articles/PMC9692064/)
(2022): the cross-language conclusion depends on which structural properties
the random baselines control. Do not present the corpus finding as an uncontested
universal law or a mandate to minimize every dependency.

Martinez, Mollica, and Gibson (2022),
[Poor writing, not specialized concepts, drives processing difficulty in legal language](https://scholarship.law.tamu.edu/facscholar/2400/).
Two experiments found lower recall and comprehension for legal excerpts with
difficult writing features; center embedding especially impaired recall.
This gives direct behavioral support for moving interruptions out of clauses.
The findings concern legal texts, not every genre or every passive construction.

Editorial application: finish the main subject–verb relationship early. Preserve
the legal or technical content while moving qualifications to a place where
readers already know what is being qualified.

## Helpful redundancy

Jaeger (2010),
[Redundancy and reduction: Speakers manage syntactic information density](https://sites.socsci.uci.edu/~rfutrell/readings/jaeger2010redundancy.pdf).
An analysis of spontaneous speech relates optional complementizer “that” to
information density, accounting for other production factors. This concerns
complement clauses, not specifically the relative clauses in the AI study.
It supports context-sensitive reduction, not “always include that.”

Editorial application: keep small grammatical cues when upcoming material is
unexpected or potentially ambiguous. Shortening is useful when predictability
already supplies the missing structure.

## Connections between sentences

Van Silfhout, Evers-Vermeul, Mak, and Sanders (2014),
[Connectives and layout as processing signals](https://research-portal.uu.nl/en/publications/connectives-and-layout-as-processing-signals-how-textual-features/).
In secondary-school texts, connectives facilitated processing, especially with
continuous layout; putting each sentence on a new line slowed processing.
This supports retaining explicit relationships between sentences, not banning
lists, which were not the same manipulation.

[How Robust Is Discourse Processing for Native Readers?](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2022.822151/full)
(2022) found robust processing by adult native readers under its connective
manipulations. Benefits depend on readers, relations, and task. Adding transitions
everywhere is not an evidence-based requirement.

Editorial application: signal relationships the intended reader might otherwise
miss. “Because” and “although” should express the real relationship; a sequence
of “furthermore” and “moreover” cannot supply missing reasoning.

## Vocabulary and judgments of fluency

Oppenheimer (2006),
[Consequences of erudite vernacular utilized irrespective of necessity: Problems with using long words needlessly](https://doi.org/10.1002/acp.1178).
Unnecessary linguistic complexity reduced judgments of authors' intelligence;
processing fluency mediated the effect. These are primarily judgments about
writers, not proof that all shorter words improve comprehension or accuracy.

Editorial application: avoid impressive-sounding substitutions with no gain in
meaning. Keep specialized vocabulary when it communicates efficiently to the
audience, and explain it when the reader needs help.

## Worked revisions and boundaries

| Draft | Possible revision | Why / boundary |
| --- | --- | --- |
| “The report the analyst the team hired wrote is ready.” | “The team hired an analyst. The analyst's report is ready.” | Removes nested object relatives. If the hiring detail is already known, omit its repetition instead. |
| “The service, after checking the credentials supplied by each client and consulting the access rules, accepts the request.” | “The service checks the client's credentials and the access rules before accepting the request.” | Keeps the action close to its subject while preserving the order of events. |
| “Customer account recovery failure notification settings” | “Settings for notifying customers when account recovery fails” | Names the relationships. Confirm that customers are the recipients; the original phrase could mean something else. |
| “Calendar the rollout review.” | “Schedule the rollout review.” | Uses an ordinary verb. “Email the review” is already conventional and needs no similar expansion. |
| “This retry policy eats the latency budget.” | “This retry policy uses up the time allowed for a response.” | Makes the metaphor explicit if that is the intended meaning. Keep the original for an audience that readily understands it. |
| “The cache was empty. The request was slow.” | “The request was slow because the cache was empty.” | Clarifies causality only if that causal claim is established. Otherwise preserve the two observations. |
| “The request failed. This was unexpected.” | “The request failed, although we expected it to succeed.” | Makes the contrast explicit. Either version may already be clear enough. |

The human-facing requirements also include stable referents, honest uncertainty,
preservation of scope, and adaptation to genre. These are editorial safeguards,
not separate experimental conclusions from the AI paper. Do not infer blanket
bans on metaphor, passives, technical terms, or unusual phrasing from this work.

## Evaluating future changes

Judge drafts by whether the intended reader can identify the main claim, actors,
conditions, and reasoning without backtracking. Compare accuracy before and after
revision. Include both passages that need repair and already-clear passages that
should remain intact; otherwise evaluation rewards gratuitous rewriting.

Useful cases include a novice explanation, an expert technical note, an ambiguous
noun chain, a heavily nested sentence, a familiar metaphor, an intentional voice,
and a sentence whose uncertainty or exception must survive simplification.
Human comprehension checks are preferable to treating feature counts, word
counts, readability grades, or AI-detector scores as success criteria.
