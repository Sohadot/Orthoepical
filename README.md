# Orthoepical

**Pronunciation Integrity for Voice AI**

A sovereign terminological asset by Sohadot.

> A voice can sound right. And still say it wrong.

## Foundation
- [OE-001 — Orthoepical Error](terminology/orthoepical-error.md)
- [Error record schema](terminology/error-record.schema.json) and [illustrative record](terminology/examples/contextual-mismatch.json)
- [Founding doctrine](governance/doctrine.md), [scope lock](governance/scope-lock.md), [decision log](governance/decision-log.md)
- [Evidence acceptance policy](methodology/evidence-acceptance.md)

## Linguistic Architecture
- [Design system](governance/DESIGN_SYSTEM.md)
- Static source in `site/`; social-card vector source in `design/social-card.svg`.
- Build: install Python 3, Node.js, librsvg2-bin and fonts-dejavu-core; run `python3 scripts/build.py`, `python3 scripts/check_site.py` and `node --check site/assets/chamber.js`.
- Serve only `dist/` at the domain root (for example `python3 -m http.server --directory dist 8000`). GitHub Pages deployment requires Pages source set to GitHub Actions and the custom domain configured and verified. DNS and HTTPS must be checked separately. All four pages use a generated PNG social card.

## Status
Sprint 01 and visual implementation 01B. The static surface is conceptual; deployment must be verified separately. Global-50 is planned; no validated dataset, DOI, operating product, independent endorsement or engine compatibility claim exists yet. GitHub is the technical source of truth. Intended public reference: https://orthoepical.com/orthoepical-error/.

The term is proposed for Voice AI, not an established standard. No claim of exclusivity over the word or its meaning. No license is granted by implication; release-specific rights must be established before redistribution.
