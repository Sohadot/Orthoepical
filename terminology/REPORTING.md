# Reporting an orthoepical error — quick reference
Schema: [`error-record.schema.json`](error-record.schema.json) v1.1 (v1.0 records stay valid). Proposed terminology, not an industry standard.

## Relation to `pronunciation_error`
`orthoepical_error` is a **specialization** of the general category `pronunciation_error`, not a replacement. Set `"parent_category": "pronunciation_error"` so tools that only know the general label can still count the record. Keep using plain `pronunciation_error` when none of the following matters. `orthoepical_error` adds value when the judgement depends on:

- **context**: the right reading depends on meaning or grammar (*lead*, *couvent*), tag `contextual_mismatch`;
- **lexical stress**: segments are right but stress is not, tag `lexical_stress_error`;
- **accepted variants**: the output must be compared against a *set* of legitimate pronunciations, not a single one;
- **named-entity identity**: a person, place or brand has a scoped, documented pronunciation, tag `named_entity_mismatch`.

Accent, dialect and language-specific adaptation are not errors in themselves. If the evidence is missing or conflicting, report `"assessment": "unresolved"`.

## Record kinds and assessments
| `record_kind` | `assessment` | Meaning |
| --- | --- | --- |
| `illustrative` | `illustrative` | Constructed teaching example. No `system` or `observed_on`. |
| `observation` | `unresolved` | Real system output; reference or evidence not yet decisive. |
| `observation` | `confirmed` | Real system output; deviation from a cited reference confirmed. |

An observation always carries `observation_evidence` (where the audio or log is kept) and a non-illustrative `reference.basis`.

## Copyable templates
Replace every `<…>` value. These are templates, not records.

```json
{
  "schema_version": "1.1",
  "record_kind": "observation",
  "error_type": "orthoepical_error",
  "parent_category": "pronunciation_error",
  "subtypes": ["contextual_mismatch"],
  "locale": "<BCP 47 tag, e.g. en-US>",
  "target": "<word or name>",
  "context": "<sentence containing the target>",
  "accepted_ipa": ["<IPA>"],
  "observed_ipa": "<IPA heard>",
  "reference": {"basis": "linguistic_reference", "source": "<URL or citation>", "scope": "<variety and sense>"},
  "assessment": "unresolved",
  "observation_evidence": "<path or URL of the stored audio/log>",
  "system": {"name": "<engine>", "version": "<version>", "voice": "<voice id>"},
  "observed_on": "<YYYY-MM-DD>"
}
```

Minimal CSV header for spreadsheets:
```
schema_version,record_kind,error_type,parent_category,subtypes,locale,target,context,accepted_ipa,observed_ipa,reference_basis,reference_source,reference_scope,assessment
```
Use `;` to separate multiple `subtypes` or `accepted_ipa` values.

## Validated examples
- [contextual-mismatch.json](examples/contextual-mismatch.json) — *lead* (illustrative, v1.0)
- [lexical-stress.json](examples/lexical-stress.json) — *photograph* (illustrative, v1.1)
