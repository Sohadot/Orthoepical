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
