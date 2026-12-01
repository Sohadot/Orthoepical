# Global-50 — evidence acceptance policy
Version 1.2 | 2026-12-01 | Sprint 02B. Supersedes v1.1 without weakening the acceptance gate.

Status: **no accepted records.** Global Reference Seed v0.1 holds research candidates only (`data/candidates/global-seed-candidates.json`). Accepted records live only in `data/reference/global-seed.json`. The public research inventory retains candidate metadata and source links, not uncleared transcriptions. A public GitHub branch is public even when excluded from Pages. Keep uncleared third-party material outside public repositories; do not restore it without a documented rights decision. Software tests use original synthetic fixtures, not candidate transcriptions.

## 1. Record content
Each case requires: stable record ID; original orthographic form; transliteration where the script is not Latin; language name; BCP 47 locale; target type; relevant linguistic context; accepted pronunciation set in IPA with transcription type (phonemic `/…/` or phonetic `[…]`); legitimate variants, each with its scope (locale, region, register, or explicitly stated personal preference); source IDs from `data/sources/source-manifest.json`; verification date; pronunciation scope; redistribution rights decision; review status with reviewer role and qualification; known limitations.

Distinguish common readings of a name from an individual's stated preference. Do not publish private details or unlicensed recordings or transcriptions.

## 2. Evidence attributes
Attributes record *what kind of support exists*. They are not a numerical ranking of pronunciation accuracy and may coexist on one record.

| Attribute | Meaning | Qualifies |
| --- | --- | --- |
| **E1 — Source-Verified** | The stated pronunciation was checked against a credible linguistic reference on a recorded date. | An edited dictionary or lexicographic database (e.g. Cambridge, Merriam-Webster, CNRTL/TLFi). A collaborative wiki (e.g. Wiktionary) counts only when corroborated by a second independent source; on its own it is recorded as `source_located`. |
| **E2 — Primary-Source Verified** | Supported by a relevant authoritative or primary source, within that source's documented scope. | The brand owner's own published guidance for a brand; the name bearer for a personal name; an official toponymic or language authority. News reports *about* a primary source are secondary and do not qualify. A primary source that could not be accessed directly is recorded as `located_not_verified`. |
| **E3 — Independently Reviewed** | A qualified person, independent of the compiler, reviewed the record and signed off. | See section 3. |

What does **not** count as E3: AI-generated transcription, automated comparison, scripted source lookup, or review by the compiler, Sohadot, or anyone paid in a way tied to the outcome. In Sprint 02B all source checks were performed by an AI assistant using scripted retrieval and are recorded as such; none is human review.

## 3. Reviewer qualification by record type
A reviewer discloses name or pseudonymous handle (published only with consent), role, qualification, affiliation and any conflict of interest.

| Target type | Minimum qualification |
| --- | --- |
| Common word, homograph, lexical stress | Linguist or phonetician with professional competence in the language variety, or a native speaker with formal phonetics training. |
| Personal name | Native speaker of the source language with phonetics competence; for a stated individual preference, the name bearer or their documented statement. |
| Place name | Native speaker of the local language with phonetics competence; an official toponymic source if one exists. |
| Brand | Reviewer competent in the brand's source language; plus the owner's published guidance (E2) for any "official" claim. |
| Tonal or pitch-accent language | Additionally competent in tone or accent notation (e.g. Chao tone letters, Japanese pitch accent). |
| Cross-script / transliteration | Competent in both scripts and in the romanization system used. |

## 4. Acceptance gate (all required)
1. At least E1 or E2, and **E3**. (v1.0: "Every released case requires qualified review.")
2. A documented redistribution decision of `cleared` for every redistributed component (IPA text, notes, audio).
3. Variants scoped; no legitimate accent, dialect, language-specific adaptation or individual realization classified as an error.
4. Context-dependent forms carry their context and are never exported as unconditional overrides.
5. No unresolved source conflict.

Missing, insufficient or conflicting evidence keeps the record in `candidate` or `unresolved`. A candidate that cannot meet the gate remains unresolved or is omitted from a release rather than accepted at a lower standard. If fewer cases are verified than targeted, the actual count is released under an accurate name.

## 5. Rights
Sources are cited by URL and used for verification. Dictionary text and audio are not copied. Short IPA transcriptions authored or confirmed by the reviewer are the redistributed content; where a transcription is taken from a CC BY-SA source, ShareAlike applicability must be decided before release. Every release states its own license (see `LICENSING.md`).

## 6. Exports and compatibility
Canonical data generates JSON, CSV and JSONL deterministically. [W3C PLS 1.0](https://www.w3.org/TR/pronunciation-lexicon/) specifies one language per document, so PLS is generated per locale and only for records whose pronunciation is context-independent. Context-dependent records get [SSML 1.1](https://www.w3.org/TR/speech-synthesis11/) examples with the context sentence. Syntax validation is not engine compatibility: test by locale, voice and feature before claiming support.

## 7. Not a benchmark
The collection is a reference collection. No benchmark, score or leaderboard without a separately approved evaluation methodology. DOI, Hugging Face and Zenodo publication follow acceptance, not precede it.
