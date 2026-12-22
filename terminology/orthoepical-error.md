# Orthoepical Error (OE-001)
Version 1.0 | 2026-12-01 | Proposed operational terminology for Voice AI

## Definition
A pronunciation error in which the spoken realization of a lexical item or named entity falls outside the set of contextually appropriate and linguistically accepted pronunciations, or conflicts with an applicable explicitly established pronunciation.

An orthoepical error may occur even when speech remains fluent, natural and intelligible. Intelligibility is not a prerequisite.

## Boundaries
Identify intended lexical item, context, output locale and applicable reference. Compare observed realization with the accepted set. Explicitly established preferences apply only within their documented scope. Missing, insufficient or conflicting evidence warrants an unresolved assessment. Legitimate accents, dialects and language-specific adaptations are not inherently errors.

Orthoepical is an existing adjective related to orthoepy. OE-001 proposes an operational use within speech generation and evaluation, not a newly discovered phenomenon or recognized standard. It specializes ordinary pronunciation-error reporting; existing labels remain valid. Wrong lexical choice is primarily a lexical/semantic error; noise or clipping alone is not an orthoepical error. Lexical stress may overlap prosody.

## Suggested tags (non-exclusive)
- contextual_mismatch: wrong reading for intended context.
- phonemic_deviation: segmental realization outside accepted reference.
- lexical_stress_error: incorrect lexical stress relative to reference.
- named_entity_mismatch: name pronunciation conflicts with scoped reference.

## Usage
Illustrative: lead read as /liːd/ in a sentence about the metal, where /lɛd/ is expected. Constructed example, not observed model failure. See [record](examples/contextual-mismatch.json), [schema](error-record.schema.json) (v1.1, adds optional `parent_category: pronunciation_error`) and the [reporting quick reference](REPORTING.md).

## Sources and related work
- [Collins: orthoepical](https://www.collinsdictionary.com/dictionary/english/orthoepical)
- [Cambridge: orthoepy](https://dictionary.cambridge.org/us/dictionary/english/orthoepy)
- [Artificial Analysis: Pronunciation Robustness](https://artificialanalysis.ai/methodology/text-to-speech/pronunciation-robustness-overview) — existing pronunciation evaluation, not an endorsement.

Intended canonical URL: https://orthoepical.com/orthoepical-error/ (not asserted live). Cite the versioned repository document until verified deployment.

## Proposed clarifications (draft, not part of version 1.0)
Proposed 2026-12-22 for review. Version 1.0 above is unchanged and remains the reference text. If this section is adopted, it takes precedence over any guidance in version 1.0 or in REPORTING.md that is inconsistent with it; until then, version 1.0 applies.

1. **Primary use.** OE-001 is written mainly for machine-generated speech, such as text-to-speech, voice agents and dubbing. It is not designed for grading language learners, accents or dialects.
2. **Same written form, or a different item.** Choosing the wrong reading of the same written word is in scope as `contextual_mismatch`: *lead* read as /liːd/ in a sentence about the metal. Producing a different item is out of scope: a substituted word, or a wrong expansion of a number, date, unit or abbreviation, such as *St.* read as "Street" before a saint's name. If the expansion is right but the resulting word is mispronounced, OE-001 applies to that word. If the context does not show which expansion was intended, the case is neither; it is kept for quality-assurance review outside the OE-001 error-record format.
3. **Order of judgement.** Check scope first, then evidence, then accepted variants, and only then choose tags.
   - If the intended item is unclear, or no usable reference with a documented scope applies, keep the case for quality-assurance review outside the OE-001 error-record format. Do not create an OE-001 record and do not invent an accepted pronunciation.
   - If a usable accepted set can be documented truthfully from a scoped reference but that reference is contested, an OE-001 record with assessment `unresolved` may be made under the existing schema. No correction is handed off from it.
   - An accepted variant for the locale and context, or a case outside scope, is not an error.
   - No observation is confirmed automatically. Tags remain non-exclusive.
4. **Open point.** Version 1.0 has no tag for lexical tone or pitch accent, and the v1.0.0 reference publication places prosody other than lexical stress out of scope while this file is silent. This draft adds no tag; that needs a later version decision.
5. **Kind of term.** OE-001 is a reporting convention. It is not a newly discovered phenomenon or an established standard.
