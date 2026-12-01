# Global-50 — evidence acceptance policy
Planned; no verified dataset records in Sprint 01.

Each case requires stable ID, original spelling, BCP 47 locale, context, target type, accepted IPA set, source URL and attribution, reviewer role/date, and documented rights for every redistributed component. Record provenance of transcriptions and variants. Distinguish phonemic from phonetic notation and common name readings from personal preferences.

Select cross-linguistic challenges: personal names, places, brands, context-dependent words, borrowings and specialized terms. No market geography restriction or claim of global representativeness.

Every released case requires qualified review. Seek authoritative primary pronunciation sources or confirmed speaker preferences when appropriate. Conflicts, missing evidence or unclear rights block release. Independent expert review is distinct from internal verification. Do not publish private details or unlicensed recordings/transcriptions.

Canonical data generates JSON/CSV/JSONL deterministically. [W3C PLS 1.0](https://www.w3.org/TR/pronunciation-lexicon/) specifies one language per document. Never export a context-dependent homograph as an unconditional override. Use [SSML](https://www.w3.org/TR/speech-synthesis11/) examples where supported. Syntax validation is not engine compatibility: test by locale, voice and feature before claiming support.

Release actual verified count under accurate name. Include dataset card, limits, license and source manifest. No benchmark or model score without separate approved evaluation protocol. DOI, Hugging Face and Zenodo publication are future steps.
