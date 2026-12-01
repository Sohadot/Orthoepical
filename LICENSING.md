# Licensing manifest — PROPOSED, NOT ACTIVE

Status: **proposal pending explicit owner approval** (Sprint 02A, 2026-12-01).
No open license is granted by this file. Until the owner approves and the license files listed below are added, all content in this repository remains © Sohadot, all rights reserved, except where a third party holds rights.

Machine-readable form: [`licensing/manifest.json`](licensing/manifest.json).

## Proposed scopes

| Scope | Paths | Proposed license | Status |
| --- | --- | --- | --- |
| OE-001 definition and designated terminology documentation | `terminology/orthoepical-error.md`, `publication/oe-001-reference.md` | CC BY 4.0 | Proposed |
| Error-record JSON Schema | `terminology/error-record.schema.json` | MIT | Proposed |
| Machine-readable reporting examples | `terminology/examples/*.json` | MIT | Proposed |
| Pronunciation reference schema | `data/schemas/*.schema.json` | MIT | Proposed |
| Future datasets | `data/reference/`, `data/exports/` | Release-specific, decided per release from verified source rights | Not yet determined; no records released |
| Research candidates and source manifest | `data/candidates/`, `data/sources/` | Rights reserved for original research notes; public source-link inventory | Not for redistribution |
| Brand identity, logo, wordmark, social artwork, website design, governance and all other unspecified original material | `design/`, `site/`, `governance/`, everything else | All rights reserved | Default |

A blanket MIT or Creative Commons license for the whole repository is explicitly rejected.

## Boundaries
- Open licenses on terminology or schemas grant no right in the Orthoepical name, brand, wordmark, logo, trademark (none is claimed as registered) or the orthoepical.com domain.
- Ordinary linguistic words such as *orthoepy*, *orthoepical* and the phrase *orthoepical error* are part of the language. Using them needs no permission from Sohadot.
- Third-party sources cited in `data/sources/` remain under their own terms. They are used for verification; pending pronunciation transcriptions are withheld from the public inventory until a documented rights decision. Public branches and PR history are not private.
- A licensed release stays licensed after any transfer of the domain or asset package.

## Ownership and dependency check (2026-12-01)
- Repository attribution is Sohadot; commit authorship does not establish legal ownership. The owner must confirm rights and authority before any grant.
- Runtime dependencies: none (static HTML/CSS/JS, no third-party scripts, fonts or trackers).
- Build-time tools: Python 3 standard library, librsvg `rsvg-convert` (LGPL, not distributed), DejaVu fonts (DejaVu/Bitstream Vera license, permissive) rasterized into the social card PNG — glyph rendering in an image is permitted by that license. CI-only: `jsonschema` (MIT), `libxml2-utils` (MIT).
- Cited dictionaries (Collins, Cambridge, Merriam-Webster) and Wiktionary (CC BY-SA 4.0) are referenced by URL, not copied.

## Activation steps (owner)
1. Approve each scope above (CC BY 4.0 grants are irrevocable for copies already distributed).
2. Add `LICENSES/CC-BY-4.0.txt` and `LICENSES/MIT.txt` with the exact SPDX texts and the copyright line `Copyright (c) 2026 Sohadot`.
3. Change `status` in `licensing/manifest.json` from `proposed` to `active` with the approval date; CI then checks the license files exist.
