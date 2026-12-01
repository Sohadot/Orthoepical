#!/usr/bin/env python3
"""Quality gates for terminology, evidence data, licensing and exports.

Usage: python3 scripts/validate_data.py [--xsd-dir DIR]
With --xsd-dir (containing W3C pls.xsd and synthesis.xsd), generated PLS and
SSML are also validated against the official schemas with xmllint.
"""
from pathlib import Path
import argparse
import copy
import glob
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import export_dataset  # noqa: E402

PLS_NS = "{http://www.w3.org/2005/01/pronunciation-lexicon}"
SSML_NS = "{http://www.w3.org/2001/10/synthesis}"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
PUBLICATION_FILES = ("publication/oe-001-reference.md", "CITATION.cff", "data/DATASET_CARD.md")
REQUIRE_PUBLICATION = True  # Sprint 02D publication files are mandatory


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def validator(rel):
    schema = load(rel)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def must_fail(v, inst, why):
    assert list(v.iter_errors(inst)), f"schema accepted an invalid record: {why}"


def tree_hash(d):
    h = hashlib.sha256()
    for p in sorted(Path(d).rglob("*")):
        if p.is_file():
            h.update(str(p.relative_to(d)).encode() + b"\0" + p.read_bytes())
    return h.hexdigest()


def check_exports(xsd_dir):
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        for d in (a, b):
            subprocess.run([sys.executable, str(ROOT / "scripts/export_dataset.py"), "--test", d],
                           check=True, capture_output=True)
        assert tree_hash(a) == tree_hash(b), "exports are not deterministic"
        files = sorted(Path(a).rglob("*"))
        pls = [p for p in files if p.suffix == ".pls"]
        ssml = [p for p in files if p.suffix == ".ssml"]
        assert pls and ssml
        for p in pls:
            raw = p.read_bytes()
            assert raw.startswith(b'<?xml version="1.0" encoding="UTF-8"?>') and b"\r" not in raw
            root = ET.fromstring(raw)
            assert root.tag == PLS_NS + "lexicon" and root.get("version") == "1.0"
            assert root.get("alphabet") == "ipa" and root.get(XML_LANG) == p.stem, p
            for lx in root:
                assert lx.findall(PLS_NS + "grapheme") and lx.findall(PLS_NS + "phoneme"), p
        for p in ssml:
            root = ET.fromstring(p.read_bytes())
            assert root.tag == SSML_NS + "speak" and root.get("version") == "1.1" and root.get(XML_LANG)
            ph = root.findall(SSML_NS + "phoneme")
            assert len(ph) == 1 and ph[0].get("alphabet") == "ipa" and ph[0].get("ph"), p
        # Context-dependent homographs must never become unconditional overrides.
        cands = export_dataset.test_collection()["records"]
        contextual = {r["orthography"] for r in cands if r["context_dependent"]}
        for p in pls:
            graphs = {g.text for g in ET.parse(p).getroot().iter(PLS_NS + "grapheme")}
            assert not graphs & contextual, (p, graphs & contextual)
        assert not any("varik" == g.text for p in pls for g in ET.parse(p).getroot().iter(PLS_NS + "grapheme")), "ambiguous regional variant exported"
        csv_rows = (Path(a) / "records.csv").read_text(encoding="utf-8").splitlines()
        assert len(csv_rows) - 1 == sum(len(r["pronunciations"]) for r in cands)
        jsonl = (Path(a) / "records.jsonl").read_text(encoding="utf-8").splitlines()
        assert [json.loads(x)["id"] for x in jsonl] == sorted(r["id"] for r in cands)
        if xsd_dir:
            for files_, xsd in ((pls, "pls.xsd"), (ssml, "synthesis.xsd")):
                r = subprocess.run(["xmllint", "--noout", "--schema", str(Path(xsd_dir) / xsd)] +
                                   [str(f) for f in files_], capture_output=True, text=True)
                assert r.returncode == 0, r.stderr
        return len(pls), len(ssml)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xsd-dir")
    args = ap.parse_args()

    # 1. Error-record schema and every public example.
    ev = validator("terminology/error-record.schema.json")
    examples = sorted((ROOT / "terminology/examples").glob("*.json"))
    for f in examples:
        rec = json.loads(f.read_text(encoding="utf-8"))
        errs = list(ev.iter_errors(rec))
        assert not errs, (f.name, errs[0].message)
        assert rec["record_kind"] == "illustrative", f"{f.name}: examples must be illustrative"
    base = json.loads(examples[0].read_text(encoding="utf-8"))
    must_fail(ev, base | {"record_kind": "observation"}, "observation without evidence")
    must_fail(ev, base | {"system": {"name": "x"}}, "illustrative with system")
    must_fail(ev, base | {"expected_ipa": "x"}, "parallel field name")

    # 2. Reference schema, candidates, accepted records, strict separation.
    rv = validator("data/schemas/pronunciation-reference.schema.json")
    sv = validator("data/schemas/source-manifest.schema.json")
    manifest = load("data/sources/source-manifest.json")
    assert not list(sv.iter_errors(manifest)), list(sv.iter_errors(manifest))[0].message
    src_ids = [s["id"] for s in manifest["sources"]]
    assert len(src_ids) == len(set(src_ids))
    assert all(s.get("redistributed") is False for s in manifest["sources"]), "source material redistribution requires separate review"
    cand = load("data/candidates/global-seed-candidates.json")
    ref = load("data/reference/global-seed.json")
    ids = []
    for coll, allowed in ((cand, {"candidate", "unresolved", "replaced"}), (ref, {"accepted"})):
        for r in coll["records"]:
            errs = list(rv.iter_errors(r))
            assert not errs, (r["id"], errs[0].message)
            assert r["status"] in allowed, (r["id"], r["status"])
            assert set(r.get("research_source_ids", [])) <= set(src_ids), r["id"]
            if r["status"] != "accepted":
                assert not r["pronunciations"], "uncleared transcriptions in public research inventory"
            for p in r["pronunciations"]:
                assert set(p["source_ids"]) <= set(src_ids), (r["id"], p["source_ids"])
                if "context_id" in p:
                    assert p["context_id"] in {c["id"] for c in r.get("contexts", [])}, r["id"]
            ids.append(r["id"])
    assert len(ids) == len(set(ids)), "record IDs must be unique across candidates and reference"
    if not ref["records"]:
        assert ref["status"] == "not_released" and ref["license"] is None
    # The acceptance gate cannot be bypassed by status alone.
    promoted = copy.deepcopy(cand["records"][1]) | {"status": "accepted"}
    must_fail(rv, promoted, "accepted without E3 review, cleared rights, license")
    reviewed = copy.deepcopy(promoted)
    reviewed["evidence"]["E3"] = "reviewed"
    reviewed["review"] = {"status": "approved", "reviewer_role": "x", "reviewer_qualification": "x",
                          "reviewer_independent": False, "reviewed_on": "2026-12-01"}
    reviewed["rights"] = {"redistribution": "cleared", "basis": "x", "license": "CC-BY-4.0"}
    must_fail(rv, reviewed, "non-independent reviewer")
    reviewed["review"]["reviewer_independent"] = True
    must_fail(rv, reviewed, "no pronunciation even with mock approval")
    # Synthetic in-memory positive schema test; never stored or treated as evidence.
    reviewed["pronunciations"] = [dict(ipa="a", transcription="phonemic", scope="Synthetic schema fixture", basis="contextual_reading", source_ids=["SRC-001"], context_id="c1")]
    assert not list(rv.iter_errors(reviewed)), "gate rejects a structurally complete synthetic fixture"

    # 3. Exports: nothing released without accepted records; generators deterministic and valid.
    released = [p for p in (ROOT / "data/exports").rglob("*") if p.is_file() and p.name != ".gitkeep"]
    assert bool(released) == bool(ref["records"]), "exports must exist exactly when records are accepted"
    n_pls, n_ssml = check_exports(args.xsd_dir)

    # 4. Canonical definition consistency across sources.
    def definition(rel):
        t = (ROOT / rel).read_text(encoding="utf-8")
        return t.split("## Definition\n", 1)[1].split("\n\n", 1)[0].strip()
    canon = definition("terminology/orthoepical-error.md")
    for rel in PUBLICATION_FILES:
        assert (ROOT / rel).is_file() or not REQUIRE_PUBLICATION, f"missing {rel}"
    if (ROOT / "publication/oe-001-reference.md").is_file():
        assert definition("publication/oe-001-reference.md") == canon, "reference publication definition drift"
    if (ROOT / "CITATION.cff").is_file():
        cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        assert "Orthoepical Error (OE-001)" in cff
        for doi in re.findall(r"\b10\.\d{4,9}/\S+", cff):
            assert doi.startswith("10.5281/zenodo."), f"unexpected DOI {doi}"

    # 5. Licensing manifest: every scoped path exists; no blanket license.
    lic = load("licensing/manifest.json")
    for scope in lic["scopes"]:
        for pat in scope["paths"]:
            assert glob.glob(str(ROOT / pat)) or pat.startswith("data/exports") or (
                pat in PUBLICATION_FILES and not REQUIRE_PUBLICATION), (scope["id"], pat)
    assert lic["status"] in ("proposed", "active")

    # 6. No unsupported claims in public-facing text.
    public = [p for p in (ROOT / "site").rglob("*.html")] + [ROOT / f for f in
              ("README.md", "data/DATASET_CARD.md", "publication/oe-001-reference.md", "terminology/REPORTING.md")
              if (ROOT / f).is_file()]
    banned = [r"\bindustry standard\b", r"\bbenchmark (score|result|leaderboard)s?\b",
              r"\bcompatible with (all|every|any)\b", r"\bpeer[- ]reviewed\b", r"\bendorsed by\b",
              r"\bthe standard for\b", r"\bworld'?s first\b", r"\bmarket[- ]lead", r"\bwidely adopted\b"]
    negation = re.compile(r"\b(not|no|never|nor|without|neither)\b[^.]{0,80}$", re.IGNORECASE)
    for p in public:
        text = re.sub(r"<[^>]+>", " ", p.read_text(encoding="utf-8"))
        for pat in banned:
            for m in re.finditer(pat, text, flags=re.IGNORECASE):
                assert negation.search(text[max(0, m.start() - 120):m.start()]), (p.name, m.group(0))

    print(f"PASS: {len(examples)} examples, {len(cand['records'])} candidates, {len(ref['records'])} accepted, "
          f"{len(src_ids)} sources, gate negative tests, deterministic exports ({n_pls} PLS, {n_ssml} SSML"
          f"{', W3C XSD-valid' if args.xsd_dir else ''}), definition consistency, licensing scopes, claim scan")


if __name__ == "__main__":
    main()
