# Decision log

| ID | Date | Decision |
| --- | --- | --- |
| D-001 | 2026-12-01 | Global cross-linguistic market; English-first. |
| D-002 | 2026-12-01 | OE-001 is proposed operational terminology, not an established standard. |
| D-003 | 2026-12-01 | Global-50 is a reference collection, not a benchmark. |
| D-004 | 2026-12-01 | Respect legitimate variants and scoped name preferences. |
| D-005 | 2026-12-01 | One canonical dataset; locale-specific PLS; contextual SSML. |
| D-006 | 2026-12-01 | Four homepage sections and three reference routes; no operational product. |
| D-007 | 2026-12-01 | Release only verified, rights-cleared evidence. |
| D-008 | 2026-12-01 | Separate knowledge distribution from acquisition outreach. |
| D-009 | 2026-12-01 | Dual-color wordmark Ortho (jade) + epical (bronze); display tier #947039 ≥24px, small tier #795321; plain spelling everywhere in text and metadata. |
| D-010 | 2026-12-01 | Acquisition: direct mailto agent@sohadot.com and verified Afternic listing; domain vs asset package distinguished; no price published without owner approval. |
| D-011 | 2026-12-01 | Selective licensing proposed (CC BY 4.0 terminology; MIT schema/examples; release-specific data; brand rights reserved). Not active until owner approval. |
| D-012 | 2026-12-01 | Social card v2 with versioned filename social-card-v2.png. |
| D-013 | 2026-12-01 | One record schema governs candidates and accepted records; acceptance gate enforced in schema and tested negatively. |
| D-014 | 2026-12-01 | PLS only for context-independent, single-variant-per-locale native forms; homographs only as contextual SSML. Exonyms excluded from PLS. |
| D-015 | 2026-12-01 | Error-record schema v1.1: optional parent_category, system, input_text, observed_on, reference_record; v1.0 records stay valid. |
| D-016 | 2026-12-01 | OE-001 reference publication v1.0.0 prepared; author recorded as Sohadot; no DOI, peer review or affiliation claimed. |
| D-017 | 2026-12-01 | Zenodo metadata kept outside /.zenodo.json until owner approval, so enabling the integration cannot publish prematurely. |

| D-018 | 2026-12-01 | Public inventory retains candidate metadata and source links only; pending transcriptions withheld; tests use synthetic fixtures. Earlier public branch/PR history may remain accessible; no history purge claimed. |
| D-019 | 2026-12-01 | Prioritize exact headword verification for Orthoepical; retain Tiziri unresolved, not a release blocker. |
| D-020 | 2026-12-22 | Exports fail closed: PLS holds at most one unconditional pronunciation per word and locale; scoped, contextual or contested forms are held and reported; the export directory must equal the one current release. Cases without a usable reference stay in QA, outside OE-001 records. |
| D-021 | 2026-12-22 | A pronunciation is exported as general only if its reviewed `scope` is exactly `General use in <locale>` or `General use in <locale>, context <id>`. No other wording is interpreted. An error record may cite a reference only for the same word, locale, context and scope. |

Open: trademark/domain history review; license activation (LICENSING.md); qualified independent reviewers for all 12 candidates; G50-012 remains unresolved until sourced; Zenodo deposit; repository settings (governance/repository-settings.md); asking-price publication decision; engine tests. No external validation claimed.
