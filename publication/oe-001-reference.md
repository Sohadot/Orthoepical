---
title: "Orthoepical Error (OE-001): An Operational Definition for Pronunciation Integrity in Voice AI"
version: "1.0.0"
date: "2026-12-01"
author: "Sohadot"
canonical_url: "https://orthoepical.com/orthoepical-error/"
repository: "https://github.com/Sohadot/Orthoepical"
doi: null            # no DOI exists yet; filled only after a real Zenodo deposit
license: "proposed CC BY 4.0 — NOT ACTIVE until owner approval (see LICENSING.md)"
status: "publication-ready draft; not archived, not peer reviewed"
---

# Orthoepical Error (OE-001): An Operational Definition for Pronunciation Integrity in Voice AI

Version 1.0.0 · 2026-12-01 · Sohadot

## Abstract
Synthetic speech is commonly judged on naturalness and intelligibility. Neither establishes that a word or name was pronounced as it should be in its context. This document proposes *orthoepical error* (code OE-001) as an operational label for that gap: a pronunciation that falls outside the accepted set for its context, or conflicts with an applicable established pronunciation, even when the speech is fluent. It specializes the general category *pronunciation_error* rather than replacing it. The document gives the definition, its boundaries, a reporting format, evidence requirements and limitations. It is proposed terminology, not an industry standard, and its usefulness depends on independent adoption that has not yet occurred.

## 1. Operational definition

### Definition
A pronunciation error in which the spoken realization of a lexical item or named entity falls outside the set of contextually appropriate and linguistically accepted pronunciations, or conflicts with an applicable explicitly established pronunciation.

An orthoepical error may occur even when speech remains fluent, natural and intelligible. Intelligibility is not a prerequisite.

## 2. Linguistic origin
*Orthoepy* is the study or practice of correct or accepted pronunciation (Cambridge; Merriam-Webster). *Orthoepical* (also *orthoepic*) is its existing adjective. Orthoepy comes via New Latin *orthoepia* from Greek *orthoepeia*, from *orth-* (straight, correct) + *epos* "word" (Merriam-Webster). OE-001 does not coin the word. It proposes a specific operational use in speech generation and evaluation.

## 3. Scope and boundaries
To assess a case, identify the intended lexical item, its context, the output locale and the applicable reference, then compare the observed realization with the accepted set.

In scope: contextual readings of homographs; segmental deviations; lexical stress; named entities with a documented, scoped pronunciation.

Out of scope: wrong lexical choice (a lexical or semantic error); noise, clipping or other signal defects alone; prosody that is not lexical stress. Lexical stress may overlap prosody.

Not errors in themselves: legitimate accents, dialects, language-specific adaptations and established exonyms. An explicitly established preference (for example a person's own name) applies only within its documented scope. Missing, insufficient or conflicting evidence warrants an *unresolved* assessment, not a confirmed error.

## 4. Relationship to existing terminology
*Pronunciation error* is the established general category in speech-quality work and remains valid. *orthoepical_error* is a narrower label for cases where the judgement depends on context, lexical stress, a set of accepted variants, or named-entity identity. Records may carry `parent_category: pronunciation_error` so existing pipelines can aggregate them. OE-001 is distinct from naturalness and intelligibility measures, which it does not replace. Existing pronunciation-robustness evaluations (for example Artificial Analysis's methodology) address related ground; they are cited as related work, not as endorsements.

## 5. Illustrative reporting examples
Both examples are constructed for teaching. They are not observed model outputs.

```json
{"schema_version": "1.0", "record_kind": "illustrative", "error_type": "orthoepical_error",
 "subtypes": ["contextual_mismatch"], "locale": "en-US", "target": "lead",
 "context": "Lead is a metal.", "accepted_ipa": ["lɛd"], "observed_ipa": "liːd",
 "reference": {"basis": "illustrative", "source": "Constructed pedagogical example; not an observed model output",
   "scope": "English sentence referring to the metal"}, "assessment": "illustrative"}
```

A lexical-stress example (`terminology/examples/lexical-stress.json`) shows a constructed stress contrast for *photograph*. Suggested subtypes (non-exclusive): `contextual_mismatch`, `phonemic_deviation`, `lexical_stress_error`, `named_entity_mismatch`.

## 6. Practical engineering applications
- **Regression triage**: label pronunciation regressions that pass naturalness checks.
- **Lexicon maintenance**: tie a fix (a PLS lexeme or a contextual SSML `<phoneme>`) to the record that motivated it, without turning context-dependent words into unconditional overrides.
- **Named-entity QA**: compare names, places and brands against scoped, sourced references while still accepting legitimate variants.
- **Reporting across teams**: the same schema serves illustrative, observed-unresolved and observed-confirmed records.

## 7. Evidence requirements
A confirmed assessment needs a cited reference with stated scope. Reference records used for comparison follow the Orthoepical evidence acceptance policy: evidence attributes E1 (source-verified), E2 (primary-source verified) and E3 (independently reviewed by a qualified person); a documented rights decision; and scoped variants. Automated lookup or AI transcription is not independent review.

## 8. Limitations
- Proposed terminology with no independent adoption to date.
- "Accepted" pronunciation is a social and scoped judgement; references disagree, and the definition defers to scoped evidence rather than resolving such disputes.
- The Global Reference Seed v0.1 contains research candidates only; no reference record has been accepted.
- Syntactic validity of PLS/SSML exports does not imply compatibility with any speech engine; none has been tested.
- English-first documentation may under-serve languages whose pronunciation norms are not codified in dictionaries.

## 9. References and source leads (checked or located 2026-12-01)
- Cambridge Dictionary, "orthoepy". https://dictionary.cambridge.org/us/dictionary/english/orthoepy
- Merriam-Webster, "orthoepy" (with orthoepic, orthoepically). https://www.merriam-webster.com/dictionary/orthoepy
- Collins English Dictionary, "orthoepical". https://www.collinsdictionary.com/dictionary/english/orthoepical (exact entry located; direct automated retrieval blocked; no manual verification asserted)
- W3C, Pronunciation Lexicon Specification (PLS) Version 1.0. https://www.w3.org/TR/pronunciation-lexicon/
- W3C, Speech Synthesis Markup Language (SSML) Version 1.1. https://www.w3.org/TR/speech-synthesis11/
- IETF BCP 47 / RFC 5646, Tags for Identifying Languages. https://www.rfc-editor.org/rfc/rfc5646
- International Phonetic Association, IPA Chart. https://www.internationalphoneticassociation.org/content/ipa-chart
- Artificial Analysis, Pronunciation Robustness methodology (related work). https://artificialanalysis.ai/methodology/text-to-speech/pronunciation-robustness-overview

## 10. Version, canonical URL and citation
- Version: 1.0.0 (2026-12-01). Changes to the definition require a new version.
- Canonical URL: https://orthoepical.com/orthoepical-error/
- Versioned source: https://github.com/Sohadot/Orthoepical (see `CITATION.cff`).
- DOI: none yet. Do not cite a DOI until one is shown here and in `CITATION.cff`.

Suggested citation: Sohadot (2026). *Orthoepical Error (OE-001): An Operational Definition for Pronunciation Integrity in Voice AI* (Version 1.0.0). https://orthoepical.com/orthoepical-error/

## 11. Licensing
Proposed: CC BY 4.0 for this document and the OE-001 definition. **Not active** until the owner approves (see `LICENSING.md`). Until then: © 2026 Sohadot, all rights reserved. Open licensing of this text would grant no rights in the Orthoepical name, wordmark or domain. Using ordinary words such as *orthoepy* or *orthoepical* needs no permission.
