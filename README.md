# Orthoepical

**Pronunciation Integrity for Voice AI**

A sovereign terminological asset by Sohadot.

> A voice can sound right. And still say it wrong.

## Foundation
- [OE-001 — Orthoepical Error](terminology/orthoepical-error.md)
- [Error record schema](terminology/error-record.schema.json) and [illustrative record](terminology/examples/contextual-mismatch.json)
- [Founding doctrine](governance/doctrine.md), [scope lock](governance/scope-lock.md), [decision log](governance/decision-log.md)
- [Evidence acceptance policy v1.2](methodology/evidence-acceptance.md) (E1/E2/E3, reviewer qualifications)
- [Reporting quick reference](terminology/REPORTING.md)

## Reference publication and data (Sprint 02)
- [OE-001 reference publication v1.0.0](publication/oe-001-reference.md), [CITATION.cff](CITATION.cff), [distribution readiness](publication/DISTRIBUTION.md)
- Global Reference Seed v0.1: [12 research candidates](data/candidates/global-seed-candidates.json), [0 accepted records](data/reference/global-seed.json), [source manifest](data/sources/source-manifest.json), [record schema](data/schemas/pronunciation-reference.schema.json), [dataset card](data/DATASET_CARD.md)
- Exports: `python3 scripts/export_dataset.py` (releases accepted records only); validation: `python3 scripts/validate_data.py [--xsd-dir DIR]` (needs `jsonschema`, `xmllint`)
- [Licensing manifest — proposed, not active](LICENSING.md)

## Linguistic Architecture
- [Design system](governance/DESIGN_SYSTEM.md)
- Static source in `site/`; social-card vector source in `design/social-card.svg`.
- Build: install Python 3 with `jsonschema`, Node.js, librsvg2-bin, libxml2-utils and fonts-dejavu-core; run `python3 scripts/validate_data.py`, `python3 scripts/build.py`, `python3 scripts/check_site.py` and `node --check site/assets/chamber.js`.
- Serve only `dist/` at the domain root (for example `python3 -m http.server --directory dist 8000`). GitHub Pages deployment requires Pages source set to GitHub Actions and the custom domain configured and verified. DNS and HTTPS must be checked separately. All four pages use the generated PNG social card `/assets/social-card-v2.png`.

## Status
Sprint 01, 01B and Sprint 02 (02A–02D). The static surface is conceptual; deployment must be verified separately. Global-50 is planned; Seed v0.1 holds a public research inventory only (source links, no pending pronunciation transcriptions). Export tests use synthetic fixtures. No accepted record, DOI, operating product, independent endorsement or engine compatibility claim exists yet. GitHub is the technical source of truth. Intended public reference: https://orthoepical.com/orthoepical-error/.

The term is proposed for Voice AI, not an established standard. No claim of exclusivity over the word or its meaning. No license is granted by implication: open licenses are proposed in [LICENSING.md](LICENSING.md) and are not active until the owner approves. Acquisition: agent@sohadot.com.
