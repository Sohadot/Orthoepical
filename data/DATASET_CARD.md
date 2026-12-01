---
# Hugging Face dataset card metadata — PREPARED, NOT PUBLISHED.
# Upload only after at least one record passes the acceptance gate and the owner approves a release license.
pretty_name: Orthoepical Global Reference Seed
license: other
license_name: release-specific-undetermined
language:
  - en
  - fr
  - ga
  - vi
  - zh
  - ja
  - de
  - pt
  - pl
  - ar
  - ber
tags:
  - pronunciation
  - text-to-speech
  - ipa
  - ssml
  - pls
  - orthoepy
size_categories:
  - n<1K
---

# Orthoepical Global Reference Seed — dataset card (v0.1.0, not released)

**Release status: not released. 0 accepted records. 12 research candidates.** No files are available for download, and no dataset structured data is published.

## Purpose
A small, evidence-backed pronunciation reference for checking Voice AI output against the *accepted set* of pronunciations for a word or name in context. It supports the proposed term Orthoepical Error (OE-001). It is a reference collection, **not a benchmark**: there is no evaluation protocol, score or leaderboard.

## Linguistic coverage (candidates)
English, French, Irish, Vietnamese, Mandarin Chinese, Japanese, German, Brazilian Portuguese, Polish, Arabic and Amazigh. Scripts: Latin, Han (simplified), Japanese, Arabic, Tifinagh. Target types: homographs, lexical stress, personal names, place names, brands. Twelve cases cannot represent the world's languages, and no representativeness is claimed.

## Record selection
Cases are chosen for linguistic challenge (context, stress, tone, nasality, cross-script mapping, identity), evidence quality and reuse rights, not geography. Candidates that cannot meet the evidence or rights standard remain unresolved or are omitted rather than accepted at a lower standard.

## Provenance
Candidate source leads cite source IDs in `data/sources/source-manifest.json` (URL, attribution, source type, access date, access result, terms). The public inventory contains no pending pronunciation transcriptions; source material stays outside the public repository until rights are cleared.

## Review method
Evidence attributes E1 (source-verified), E2 (primary-source verified) and E3 (independently reviewed) as defined in `methodology/evidence-acceptance.md`. Acceptance requires E3 by a qualified, independent reviewer, plus E1 or E2 and cleared rights. The v0.1 source checks were scripted retrieval by an AI assistant and are **not** human review.

## Licensing
Release-specific, decided from verified source rights at release time (see `LICENSING.md`). Not yet determined. The schemas are proposed for MIT. No open license is granted for the public research inventory; third-party rights remain with their holders.

## Technical formats
Generated deterministically by `scripts/export_dataset.py`: JSON, JSONL, CSV; W3C PLS 1.0 per locale (context-independent native forms only); W3C SSML 1.1 examples per context for homographs. Software test exports use synthetic fixtures; W3C XSD validation is performed in CI. **No speech engine has been tested**, so no engine compatibility is claimed.

## Limitations
- Most candidates rely on a single collaborative source so far.
- Regional variants that share one BCP 47 tag (e.g. Vietnamese) are omitted from PLS to avoid an implicit preference.
- Pitch accent and tone are only partly representable in PLS phoneme strings.
- Individual name bearers' preferences can override common readings within their scope.

## Intended uses
Pronunciation QA for TTS output; lexicon and SSML authoring; teaching the distinction between naturalness and pronunciation accuracy.

## Unintended uses
Ranking or benchmarking speech systems; treating accents, dialects or exonyms as errors; asserting a single "correct" pronunciation for a person without their scoped preference; training data for voice cloning.

## Citation
See `CITATION.cff`. No DOI yet.
