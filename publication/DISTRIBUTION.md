# Distribution readiness

| Channel | State | Blocker |
| --- | --- | --- |
| Canonical page https://orthoepical.com/orthoepical-error/ | Live (Sprint 01B); citation block added in 02D | Deploys on merge |
| GitHub Release `oe-001-v1.0.0` | Prepared (CITATION.cff, publication/oe-001-reference.md) | Owner approval of license; release creation by owner |
| Zenodo DOI | Metadata prepared in `publication/zenodo-metadata.json` | Owner Zenodo account, license approval, deposit. No DOI exists. |
| Hugging Face dataset | Card prepared in `data/DATASET_CARD.md` | 0 accepted records; release license undetermined |

Identifiers stay consistent: term code `OE-001`, publication version `1.0.0`, dataset `Orthoepical Global Reference Seed` `0.1.0`, record IDs `G50-NNN`.

After a real DOI is issued: add `identifiers` with `type: doi` to `CITATION.cff`, set `doi` in the publication front matter, and add the DOI to the citation block on /orthoepical-error/. `validate_data.py` only accepts DOIs under `10.5281/zenodo.`.

Outreach starts only after evidence is published, per scope lock gate 6.
