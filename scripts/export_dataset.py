#!/usr/bin/env python3
"""Deterministic exports of the Orthoepical Global Reference Seed.

Release mode (default) exports ONLY accepted records from data/reference/ and
refuses to write anything when none exist. Test mode (--test) renders the
original synthetic fixtures into a temporary directory so the PLS/SSML generators can
be validated; test output is never written into data/exports/.

Outputs per release: records.json, records.jsonl, records.csv,
pls/<locale>.pls (context-independent pronunciations only, one language per
document as required by W3C PLS 1.0) and ssml/<id>-<context>.ssml (one SSML 1.1
example per context for context-dependent records). No timestamps, sorted keys,
LF line endings: identical input gives byte-identical output.
"""
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
import argparse
import csv
import io
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "data/reference/global-seed.json"

PLS_NS = "http://www.w3.org/2005/01/pronunciation-lexicon"
SSML_NS = "http://www.w3.org/2001/10/synthesis"
CSV_FIELDS = ["id", "orthography", "language", "locale", "target_type", "context_id",
              "context", "ipa", "transcription", "pron_locale", "scope", "basis",
              "source_ids", "E1", "E2", "E3", "status", "license"]


def test_collection():
    """Constructed software-only fixtures; never reference evidence."""
    def rec(id_, word, locale, pronunciations, contexts=None):
        return {"id": id_, "orthography": word, "language": "Synthetic fixture",
                "locale": locale, "target_type": "homograph" if contexts else "common_word",
                "context_dependent": bool(contexts), "contexts": contexts or [],
                "pronunciations": pronunciations, "status": "synthetic_fixture",
                "evidence": {"E1": "none", "E2": "none", "E3": "none"},
                "rights": {"redistribution": "unresolved"}}
    def pron(ipa, context=None, locale=None, basis="standard_reference"):
        p = {"ipa": ipa, "transcription": "phonemic", "scope": "Synthetic software fixture",
             "basis": basis, "source_ids": []}
        if context:
            p["context_id"] = context
        if locale:
            p["locale"] = locale
        return p
    return {"collection": "Synthetic exporter fixtures", "status": "test_only",
            "license": None, "records": [
        rec("TEST-001", "mavik", "en-US", [pron("mavik")]),
        rec("TEST-002", "nuvak", "fr-FR", [pron("nyvak")]),
        rec("TEST-003", "文字例", "ja-JP", [pron("mona")]),
        rec("TEST-004", "lead", "en-US", [pron("liːd", "c1", basis="contextual_reading"),
            pron("lɛd", "c2", basis="contextual_reading")],
            [{"id": "c1", "text": "Lead the team.", "meaning": "guide"},
             {"id": "c2", "text": "Lead is a metal.", "meaning": "metal"}]),
        rec("TEST-005", "varik", "en-US", [pron("varik", basis="regional_variant"),
            pron("verik", basis="regional_variant")]),
        rec("TEST-006", "lomik", "en-US", [pron("lomik"), pron("lumik", locale="en-GB")])
    ]}


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def rows(records, license_id):
    for r in records:
        ctx = {c["id"]: c["text"] for c in r.get("contexts", [])}
        for p in r["pronunciations"]:
            yield {
                "id": r["id"], "orthography": r["orthography"], "language": r["language"],
                "locale": r["locale"], "target_type": r["target_type"],
                "context_id": p.get("context_id", ""), "context": ctx.get(p.get("context_id"), ""),
                "ipa": p["ipa"], "transcription": p["transcription"],
                "pron_locale": p.get("locale", r["locale"]), "scope": p["scope"], "basis": p["basis"],
                "source_ids": ";".join(p["source_ids"]),
                "E1": r["evidence"]["E1"], "E2": r["evidence"]["E2"], "E3": r["evidence"]["E3"],
                "status": r["status"], "license": r["rights"].get("license", license_id or ""),
            }


def pls_documents(records):
    """One lexicon per locale; contextual readings are excluded by design."""
    by_locale = {}
    for r in records:
        if r["context_dependent"]:
            continue
        native = [p for p in r["pronunciations"] if p["basis"] != "exonym_adaptation"]
        locs = [p.get("locale", r["locale"]) for p in native]
        if any(locs.count(l) > 1 for l in locs if l) and any(p["basis"] == "regional_variant" for p in native):
            continue  # several regional variants share one tag: PLS would silently prefer the first
        for p in native:  # exonyms use a different grapheme, so they are excluded
            loc = p.get("locale", r["locale"])
            by_locale.setdefault(loc, {}).setdefault(r["orthography"], [])
            if p["ipa"] not in by_locale[loc][r["orthography"]]:
                by_locale[loc][r["orthography"]].append(p["ipa"])
    docs = {}
    for loc in sorted(by_locale):
        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               f'<lexicon version="1.0" xmlns="{PLS_NS}" alphabet="ipa" xml:lang={quoteattr(loc)}>']
        for graph in sorted(by_locale[loc]):
            out.append("  <lexeme>")
            out.append(f"    <grapheme>{escape(graph)}</grapheme>")
            for ipa in by_locale[loc][graph]:  # first phoneme is the preferred one (PLS 4.6)
                out.append(f"    <phoneme>{escape(ipa)}</phoneme>")
            out.append("  </lexeme>")
        out.append("</lexicon>")
        docs[loc] = "\n".join(out) + "\n"
    return docs


def ssml_documents(records):
    docs = {}
    for r in records:
        if not r["context_dependent"]:
            continue
        for c in r["contexts"]:
            prons = [p for p in r["pronunciations"] if p.get("context_id") == c["id"]]
            if not prons:
                continue
            m = re.search(re.escape(r["orthography"]), c["text"], flags=re.IGNORECASE)
            if not m:
                raise SystemExit(f"{r['id']}: context {c['id']} does not contain {r['orthography']!r}")
            text = c["text"]
            body = (escape(text[:m.start()]) +
                    f'<phoneme alphabet="ipa" ph={quoteattr(prons[0]["ipa"])}>{escape(m.group(0))}</phoneme>' +
                    escape(text[m.end():]))
            docs[f"{r['id']}-{c['id']}"] = (
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<speak version="1.1" xmlns="{SSML_NS}" xml:lang={quoteattr(r["locale"])}>'
                f"{body}</speak>\n")
    return docs


def render(records, collection):
    records = sorted(records, key=lambda r: r["id"])
    lic = collection.get("license")
    files = {
        "records.json": dumps({k: v for k, v in collection.items() if k != "records"} | {"records": records}),
        "records.jsonl": "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in records),
    }
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=CSV_FIELDS, lineterminator="\n")
    w.writeheader()
    for row in rows(records, lic):
        w.writerow(row)
    files["records.csv"] = buf.getvalue()
    for loc, doc in pls_documents(records).items():
        files[f"pls/{loc}.pls"] = doc
    for name, doc in ssml_documents(records).items():
        files[f"ssml/{name}.ssml"] = doc
    return files


def write(files, outdir):
    for rel, content in files.items():
        p = outdir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content.encode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", metavar="OUTDIR", help="render synthetic fixtures outside repository for validation only")
    args = ap.parse_args()
    if args.test:
        out = Path(args.test).resolve()
        if out == ROOT or ROOT in out.parents:
            sys.exit("Test exports must be outside the repository")
        data = test_collection()
        write(render(data["records"], {k: v for k, v in data.items() if k != "records"}), out)
        print(f"Test exports written to {out} (synthetic fixtures; not a release)")
        return
    data = json.loads(REFERENCE.read_text(encoding="utf-8"))
    accepted = [r for r in data["records"] if r["status"] == "accepted"]
    if not accepted:
        print("No accepted records: nothing released, data/exports/ left unchanged.")
        return
    if len(accepted) != len(data["records"]):
        sys.exit("Reference file contains non-accepted records")
    import jsonschema
    schema = json.loads((ROOT / "data/schemas/pronunciation-reference.schema.json").read_text(encoding="utf-8"))
    if data.get("status") != "released" or not data.get("license"):
        sys.exit("Collection status and release license must be explicit")
    for record in accepted:
        jsonschema.Draft202012Validator(schema).validate(record)
    out = ROOT / "data/exports" / data["version"]
    write(render(accepted, {k: v for k, v in data.items() if k != "records"}), out)
    print(f"Released {len(accepted)} records to {out}")


if __name__ == "__main__":
    main()
