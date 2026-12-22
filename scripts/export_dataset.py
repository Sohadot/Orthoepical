#!/usr/bin/env python3
"""Deterministic exports of the Orthoepical Global Reference Seed.

Release mode (default) exports ONLY accepted records from data/reference/ and
refuses to write anything when none exist. Test mode (--test) renders the
original synthetic fixtures into a temporary directory so the PLS/SSML generators can
be validated; test output is never written into data/exports/.

Outputs per release: records.json, records.jsonl, records.csv,
pls/<locale>.pls (unconditional pronunciations only, one language per
document as required by W3C PLS 1.0) and ssml/<id>-<context>.ssml (one SSML 1.1
example per context for context-dependent records). No timestamps, sorted keys,
LF line endings: identical input gives byte-identical output.

Data defects stop the export before anything is written. Forms that are scoped,
contextual or contested are left out of PLS/SSML and reported as HELD lines.
A form is general only if its reviewed scope is exactly the statement built by
general_scope(), e.g. "General use in en-US"; any other scope text keeps it out.
"""
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
import argparse
import csv
import io
import json
import re
import shutil
import sys
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "data/reference/global-seed.json"
EXPORTS = ROOT / "data/exports"

PLS_NS = "http://www.w3.org/2005/01/pronunciation-lexicon"
SSML_NS = "http://www.w3.org/2001/10/synthesis"
CSV_FIELDS = ["id", "orthography", "language", "locale", "target_type", "context_id",
              "context", "ipa", "transcription", "pron_locale", "scope", "basis",
              "source_ids", "E1", "E2", "E3", "status", "license"]


FIXTURE_SCOPE = "Synthetic software fixture"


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
        p = {"ipa": ipa, "transcription": "phonemic", "scope": FIXTURE_SCOPE,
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


class ExportError(ValueError):
    """The input cannot be exported safely. Raised before anything is written."""


# --- Shared lint ------------------------------------------------------------
# These checks catch placeholders and unsafe identifiers. They do not establish
# that a transcription is correct; that remains the evidence gate's decision.

IPA_NAMES = ("LATIN SMALL LETTER", "LATIN LETTER", "LATIN SMALL LIGATURE", "GREEK SMALL LETTER",
             "MODIFIER LETTER", "SUPERSCRIPT LATIN SMALL LETTER", "COMBINING ")
IPA_EXTRA = set(" .|-\u2016\u203f\u2197\u2198")  # breaks, linking tie, global rise and fall
PLACEHOLDER_WORDS = {"todo", "tbd", "tba", "unknown", "placeholder", "pending", "missing",
                     "null", "none", "undefined", "xxx"}


def words_of(text):
    return {w for w in re.split(r"[\W_]+", text.casefold()) if w}


def ipa_problem(ipa):
    """Reason a string cannot be an IPA transcription, or None. Not proof of correctness."""
    if not ipa.strip():
        return "blank transcription"
    if ipa != ipa.strip():
        return "surrounding whitespace in transcription"
    if words_of(ipa) & PLACEHOLDER_WORDS:
        return "placeholder instead of a transcription"
    if any(c not in IPA_EXTRA and not unicodedata.name(c, "").startswith(IPA_NAMES) for c in ipa):
        return "character that is not an IPA symbol"
    if not any(unicodedata.category(c) in ("Ll", "Lo") for c in ipa):
        return "transcription contains no sound symbol"
    return None


def text_problem(text):
    """Reason a citation, scope or evidence string is unusable, or None."""
    if not words_of(text):
        return "blank text"
    if re.search(r"<[^>]*>", text) or words_of(text) <= PLACEHOLDER_WORDS:
        return "placeholder text"
    return None


def same_ipa(ipa):
    return unicodedata.normalize("NFC", ipa.strip().strip("/[]").strip())


def match_key(text):
    """Collision key only: equal keys mean 'possibly the same written word'.
    Never used as output and never a claim that two spellings are equivalent."""
    text = unicodedata.normalize("NFKD", text).casefold()
    text = "".join(c for c in text if unicodedata.category(c) != "Cf" and c != "\u0307")
    text = text.replace("\u0131", "i").replace("\u2019", "'").replace("\u02bc", "'")
    return " ".join(unicodedata.normalize("NFC", text).split())


LOCALE = re.compile(r"[A-Za-z]{2,3}(-[A-Za-z]{4})?(-([A-Za-z]{2}|[0-9]{3}))?"
                    r"(-([A-Za-z0-9]{5,8}|[0-9][A-Za-z0-9]{3}))*")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
VERSION = re.compile(r"(0|[1-9][0-9]{0,5})(\.(0|[1-9][0-9]{0,5})){2}")
PATH_PART = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,140}")


def canonical_locale(tag):
    """BCP 47 letter case (en-us -> en-US). Syntax only; extensions are refused."""
    if not LOCALE.fullmatch(tag):
        raise ExportError("invalid locale tag")
    head, *rest = tag.split("-")
    return "-".join([head.lower()] + [s.title() if len(s) == 4 and s.isalpha() else
                                      s.upper() if len(s) == 2 else s.lower() for s in rest])


def overlaps(a, b):
    """Could one speaker's locale match both canonical tags? A missing script or
    region matches any (en-Latn / en-US), and so does a numeric area such as 419.
    Variant subtags never separate two tags."""
    def parts(tag):
        head, *rest = tag.split("-")
        script = rest.pop(0) if rest and len(rest[0]) == 4 and rest[0].isalpha() else None
        region = rest[0] if rest and re.fullmatch(r"[A-Z]{2}", rest[0]) else None
        return head, script, region
    (lang_a, *sub_a), (lang_b, *sub_b) = parts(a), parts(b)
    return lang_a == lang_b and all(x is None or y is None or x == y for x, y in zip(sub_a, sub_b))


def effective_locale(record, pron):
    return canonical_locale(pron.get("locale", record["locale"]))


def general_scope(locale, context_id=None):
    """The only scope text that states general applicability. The reviewer approves it
    with the record; no other wording is interpreted."""
    return f"General use in {locale}" + (f", context {context_id}" if context_id else "")


def is_general(record, pron):
    if record["status"] == "synthetic_fixture":  # not a schema status: impossible in a release
        return pron["scope"] == FIXTURE_SCOPE
    return pron["scope"] == general_scope(effective_locale(record, pron), pron.get("context_id"))


def form(pron):
    return same_ipa(pron["ipa"]), pron["transcription"]


# --- Input checks -----------------------------------------------------------

def structural_problems(records, statuses):
    """Data defects that make any rendering unsafe. Messages carry record IDs only."""
    out, seen = [], set()
    for n, r in enumerate(records):
        rid = r["id"] if IDENTIFIER.fullmatch(r["id"]) else f"record #{n + 1}"

        def bad(why):
            out.append(f"{rid}: {why}")
        if rid != r["id"]:
            bad("unsafe record ID")
        if r["id"].casefold() in seen:
            bad("duplicate record ID")
        seen.add(r["id"].casefold())
        if r["status"] not in statuses:
            bad("status is not exportable")
        for tag in [r["locale"]] + [p["locale"] for p in r["pronunciations"] if "locale" in p]:
            if not LOCALE.fullmatch(tag):
                bad("invalid locale tag")
        contexts = [c["id"] for c in r.get("contexts", [])]
        if any(not IDENTIFIER.fullmatch(c) for c in contexts):
            bad("unsafe context ID")
        if len({c.casefold() for c in contexts}) != len(contexts):
            bad("duplicate context ID")
        if not match_key(r["orthography"]):
            bad("blank orthography")
        for text in [r["orthography"]] + [c["text"] for c in r.get("contexts", [])]:
            if any(unicodedata.category(c) in ("Cc", "Cs", "Cn") for c in text):
                bad("control or unassigned character in text")
        for p in r["pronunciations"]:
            if ipa_problem(p["ipa"]):
                bad(ipa_problem(p["ipa"]))
            if "context_id" in p and p["context_id"] not in contexts:
                bad("pronunciation refers to an undefined context")
    return out


def release_problems(data):
    """Everything that must hold before a release, including an empty one.
    Shared with validate_data.py. Not evidence that a source or license is valid."""
    import jsonschema

    def load(rel):
        return json.loads((ROOT / rel).read_text(encoding="utf-8"))

    def check(schema, item, name):
        for e in schema.iter_errors(item):
            where = "/".join(str(x) for x in e.absolute_path) or "top level"
            out.append(f"{name}: schema rule '{e.validator}' failed at {where}")
    out = []
    record_schema = jsonschema.Draft202012Validator(load("data/schemas/pronunciation-reference.schema.json"))
    source_schema = jsonschema.Draft202012Validator(load("data/schemas/source-manifest.schema.json"))
    manifest = load("data/sources/source-manifest.json")
    research = load("data/candidates/global-seed-candidates.json")["records"]
    check(source_schema, manifest, "source manifest")
    for name, records in (("candidate", research), ("record", data["records"])):
        for n, r in enumerate(records):
            check(record_schema, r, f"{name} #{n + 1}")
    if out:
        return sorted(out)
    sources = [s["id"] for s in manifest["sources"]]
    if len(sources) != len(set(sources)):
        out.append("source manifest: duplicate source ID")
    out += [f"{s['id']}: redistributed source material needs separate review"
            for s in manifest["sources"] if s.get("redistributed") is not False]
    candidates = [r["id"] for r in research]
    if len(candidates) != len(set(candidates)):
        out.append("duplicate candidate ID")
    for r in research:
        if r["status"] == "accepted" or r["pronunciations"]:
            out.append(f"{r['id']}: research candidate is accepted or holds a transcription")
    if not VERSION.fullmatch(str(data.get("version"))):
        out.append("collection version must be MAJOR.MINOR.PATCH")
    if not data["records"]:
        if data.get("status") != "not_released" or data.get("license") is not None:
            out.append("an empty collection must be not_released and unlicensed")
    elif data.get("status") != "released" or not str(data.get("license") or "").strip():
        out.append("collection status and release license must be explicit")
    out += structural_problems(data["records"], {"accepted"})
    for r in data["records"] + research:
        cited = set(r.get("research_source_ids", [])).union(*(p["source_ids"] for p in r["pronunciations"]))
        if not cited <= set(sources):
            out.append(f"{r['id']}: cites a source missing from the source manifest")
    for r in data["records"]:
        if r["id"] in candidates:
            out.append(f"{r['id']}: also listed as a research candidate")
        if any(text_problem(p["scope"]) for p in r["pronunciations"]):
            out.append(f"{r['id']}: placeholder pronunciation scope")
    return sorted(set(out))


# --- Rendering --------------------------------------------------------------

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


def pls_documents(records, held):
    """One lexicon per locale. A PLS entry applies to every occurrence of its
    grapheme, so a form is written only if nothing in the collection suggests that
    it is scoped, contextual or contested. Everything else is reported in held.
    A form whose scope is unclear still counts as a competitor."""
    contextual, blocked, forms = set(), [], {}
    for r in records:
        key = match_key(r["orthography"])
        if r["context_dependent"] or any(p["basis"] == "contextual_reading" or "context_id" in p
                                         for p in r["pronunciations"]):
            for loc in [canonical_locale(r["locale"])] + [effective_locale(r, p) for p in r["pronunciations"]]:
                contextual.add((loc.split("-")[0], key))
    for r in records:
        key, home = match_key(r["orthography"]), canonical_locale(r["locale"])
        for p in r["pronunciations"]:
            loc = effective_locale(r, p)
            if (loc.split("-")[0], key) in contextual:
                held.append(f"PLS {r['id']}: word is context-dependent")
            elif p["basis"] == "regional_variant" and set(loc.split("-")) <= set(home.split("-")):
                blocked.append((loc, key))
                held.append(f"PLS {r['id']}: regional variant without its own locale tag")
            elif p["basis"] not in ("standard_reference", "regional_variant"):
                held.append(f"PLS {r['id']}: {p['basis']} is not an unconditional pronunciation")
            else:
                forms.setdefault((loc, key), []).append((r, p))
    by_locale = {}
    for (loc, key), found in forms.items():
        rivals = {form(p) for (l, k), f in forms.items()
                  if k == key and overlaps(l, loc) for _, p in f}
        if len(rivals) > 1 or any(k == key and overlaps(l, loc) for l, k in blocked):
            held += [f"PLS {r['id']}: competing pronunciations for one word and locale" for r, _ in found]
            continue
        for r, p in found:
            if not is_general(r, p):
                held.append(f"PLS {r['id']}: general use is not stated in the reviewed scope")
                continue
            by_locale.setdefault(loc, {})[r["orthography"]] = unicodedata.normalize("NFC", p["ipa"])
    docs = {}
    for loc in sorted(by_locale):
        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               f'<lexicon version="1.0" xmlns="{PLS_NS}" alphabet="ipa" xml:lang={quoteattr(loc)}>']
        for graph, ipa in sorted(by_locale[loc].items()):
            out.append("  <lexeme>")
            out.append(f"    <grapheme>{escape(graph)}</grapheme>")
            out.append(f"    <phoneme>{escape(ipa)}</phoneme>")
            out.append("  </lexeme>")
        out.append("</lexicon>")
        docs[loc] = "\n".join(out) + "\n"
    return docs


UNSPACED = ("CJK ", "HIRAGANA ", "KATAKANA", "THAI ", "LAO ", "KHMER ", "MYANMAR ", "TIBETAN ")


def locate(word, text):
    """The only occurrence of word in text, if it is visibly delimited; else None.

    Not a tokenizer. Scripts written without spaces give no word boundary, so an
    occurrence touching such a letter makes the whole context ambiguous."""
    def letter(i):
        return 0 <= i < len(text) and (text[i].isalnum() or text[i] == "_" or
                                       unicodedata.category(text[i])[0] == "M" or
                                       unicodedata.category(text[i]) == "Cf")

    def joined(i, step):
        return letter(i) or (0 <= i < len(text) and text[i] in "'\u2019\u02bc-\u2010\u2011" and letter(i + step))
    whole = []
    for m in re.finditer(re.escape(word), text, flags=re.IGNORECASE):
        before, after = m.start() - 1, m.end()
        if not joined(before, -1) and not joined(after, 1):
            whole.append(m)
        elif any(letter(i) and unicodedata.name(text[i], "").startswith(UNSPACED) for i in (before, after)):
            return None
    return whole[0] if len(whole) == 1 else None


def context_key(text):
    """Collision key for a sentence or meaning: letters and digits only."""
    return " ".join(re.findall(r"\w+", match_key(text)))


def reading_claims(records):
    """(locale, word, sentence, meaning, form) for each reading that could
    apply to a sentence. A reading given without a context applies to every sentence."""
    out = []
    for r in records:
        contexts = {c["id"]: c for c in r.get("contexts", [])}
        for p in r["pronunciations"]:
            if p["basis"] in ("contextual_reading", "standard_reference", "regional_variant"):
                c = contexts.get(p.get("context_id"))
                out.append((effective_locale(r, p), match_key(r["orthography"]),
                            c and context_key(c["text"]), c and context_key(c["meaning"]), form(p)))
    return out


def ssml_documents(records, held):
    """One example per context, only when a single reading in the record's own
    locale applies and its position in the sentence is unambiguous. Readings are
    compared across records by sentence and by meaning, never by context ID."""
    docs, claims = {}, reading_claims(records)
    for r in records:
        if not r["context_dependent"]:
            continue
        home = canonical_locale(r["locale"])
        if any("context_id" not in p for p in r["pronunciations"]):
            held.append(f"SSML {r['id']}: pronunciation without a context")
        for c in r["contexts"]:
            name, prons, contested = f"{r['id']}-{c['id']}", [], False
            for p in r["pronunciations"]:
                if p.get("context_id") != c["id"]:
                    continue
                if effective_locale(r, p) != home:
                    held.append(f"SSML {name}: pronunciation locale differs from the sentence locale")
                elif p["basis"] == "regional_variant":
                    contested = True
                elif p["basis"] not in ("contextual_reading", "standard_reference"):
                    held.append(f"SSML {name}: {p['basis']} is not a general contextual reading")
                else:
                    prons.append(p)
            text = c["text"]
            if prons and not re.search(re.escape(r["orthography"]), text, flags=re.IGNORECASE):
                raise ExportError(f"{name}: context does not contain the target")
            word, sentence, meaning = match_key(r["orthography"]), context_key(c["text"]), context_key(c["meaning"])
            forms = {form(p) for p in prons}
            forms |= {f for loc, w, s, m, f in claims if prons and w == word and overlaps(loc, home)
                      and (s is None or s == sentence or m == meaning)}
            if contested or len(forms) > 1:
                held.append(f"SSML {name}: competing readings for one context")
                continue
            if not prons:
                held.append(f"SSML {name}: no exportable reading")
                continue
            if not any(is_general(r, p) for p in prons):
                held.append(f"SSML {name}: general use is not stated in the reviewed scope")
                continue
            m = locate(r["orthography"], text)
            if not m:
                held.append(f"SSML {name}: target is not one clearly delimited word")
                continue
            ipa = unicodedata.normalize("NFC", prons[0]["ipa"])
            body = (escape(text[:m.start()]) +
                    f'<phoneme alphabet="ipa" ph={quoteattr(ipa)}>{escape(m.group(0))}</phoneme>' +
                    escape(text[m.end():]))
            add(docs, name, '<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<speak version="1.1" xmlns="{SSML_NS}" xml:lang={quoteattr(home)}>'
                f"{body}</speak>\n")
    return docs


def add(files, key, content):
    """Insert a new key; two outputs may not share a name on any filesystem."""
    if key.casefold() in {k.casefold() for k in files}:
        raise ExportError("two outputs would use the same path")
    files[key] = content


def render(records, collection, held=None, statuses=("accepted",)):
    """Return {relative path: text}. Forms left out are appended to held."""
    problems = structural_problems(records, statuses)
    if problems:
        raise ExportError("; ".join(problems))
    notes = []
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
    for loc, doc in pls_documents(records, notes).items():
        add(files, f"pls/{loc}.pls", doc)
    for name, doc in ssml_documents(records, notes).items():
        add(files, f"ssml/{name}.ssml", doc)
    if held is not None:
        held += sorted(set(notes))
    return files


# --- Writing ----------------------------------------------------------------

def check_paths(files):
    for rel in files:
        parts = rel.split("/")
        if not 1 <= len(parts) <= 2 or not all(PATH_PART.fullmatch(p) for p in parts):
            raise ExportError("unsafe output path")


def publish(files, target):
    """Write all files or none: stage beside target, verify, then rename into place."""
    check_paths(files)
    target = Path(target)
    if target.is_symlink() or target.parent.resolve() != target.parent.absolute():
        raise ExportError("output location passes through a symbolic link")
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise ExportError("output location already exists and is not an empty directory")
    target.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".staging-", dir=target.parent))
    try:
        for rel, content in files.items():
            p = stage / rel
            p.parent.mkdir(exist_ok=True)
            if not p.resolve().is_relative_to(stage.resolve()):
                raise ExportError("output path leaves the output directory")
            with open(p, "xb") as fh:
                fh.write(content.encode("utf-8"))
        if any((stage / rel).read_bytes() != content.encode("utf-8") for rel, content in files.items()):
            raise ExportError("staged output does not match rendered output")
        stage.chmod(0o755)
        if target.exists():
            target.rmdir()
        stage.rename(target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def export_tree_problems(data, exports=None):
    """Compare the whole export directory with the one current release.
    Reports stale or unexpected files; never deletes them."""
    exports = Path(exports or EXPORTS)
    expected = {".gitkeep": b""}
    if data["records"]:
        for rel, content in render(data["records"], {k: v for k, v in data.items() if k != "records"}).items():
            expected[f"{data['version']}/{rel}"] = content.encode("utf-8")
    if exports.is_symlink() or not exports.is_dir():
        return ["data/exports is not a regular directory"]
    out, found = [], set()
    for p in sorted(exports.rglob("*")):
        rel = p.relative_to(exports).as_posix()
        if p.is_symlink():
            out.append(f"symbolic link in exports: {rel}")
        elif p.is_dir():
            if not any(e.startswith(rel + "/") for e in expected):
                out.append(f"unexpected export directory: {rel}")
        elif rel not in expected:
            out.append(f"unexpected or stale export: {rel}")
        else:
            found.add(rel)
            if not p.is_file() or p.read_bytes() != expected[rel]:
                out.append(f"export differs from accepted records: {rel}")
    out += [f"missing export: {rel}" for rel in sorted(set(expected) - found - {".gitkeep"})]
    return out


def release():
    data = json.loads(REFERENCE.read_text(encoding="utf-8"))
    problems = release_problems(data)
    if problems:
        raise ExportError("; ".join(problems))
    if not data["records"]:
        stale = export_tree_problems(data)
        if stale:
            raise ExportError("data/exports/ needs a manual decision; nothing changed: " + "; ".join(stale))
        print("No accepted records: nothing released, data/exports/ left unchanged.")
        return
    held = []
    files = render(data["records"], {k: v for k, v in data.items() if k != "records"}, held)
    out = EXPORTS / data["version"]
    for note in held:
        print("HELD", note)
    current = export_tree_problems(data)
    if not current:
        print(f"Release {data['version']} is already current: nothing written.")
        return
    if any(not p.startswith("missing export: ") for p in current) or out.exists():
        raise ExportError("data/exports/ needs a manual decision; nothing written: " + "; ".join(current))
    publish(files, out)
    print(f"Released {len(data['records'])} records to {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", metavar="OUTDIR", help="render synthetic fixtures into a new or empty directory outside the repository, for validation only")
    args = ap.parse_args()
    try:
        if not args.test:
            return release()
        out = Path(args.test).resolve()
        if out == ROOT or ROOT in out.parents:
            raise ExportError("Test exports must be outside the repository")
        data, held = test_collection(), []
        files = render(data["records"], {k: v for k, v in data.items() if k != "records"}, held,
                       statuses=("synthetic_fixture",))
        publish(files, out)
        for note in held:
            print("HELD", note)
        print(f"Test exports written to {out} (synthetic fixtures; not a release)")
    except ExportError as e:
        sys.exit(f"Export refused: {e}")


if __name__ == "__main__":
    main()
