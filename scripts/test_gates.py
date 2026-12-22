#!/usr/bin/env python3
"""Permanent regression tests for the export and evidence gates.

Run directly, or through validate_data.py (which CI calls). Every record is
synthetic: nothing here is a real pronunciation, observation or reference.
Tests that write files use a temporary copy of the repository.
"""
from pathlib import Path
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import export_dataset as X  # noqa: E402
import validate_data as V  # noqa: E402

REFUSED = (ValueError, SystemExit)
LEAD = [{"id": "c1", "text": "Please lead the team.", "meaning": "guide"},
        {"id": "c2", "text": "Lead is a metal.", "meaning": "metal"}]


def pron(ipa="mavik", basis="standard_reference", **extra):
    return {"ipa": ipa, "transcription": "phonemic", "basis": basis, "source_ids": ["SRC-001"]} | extra


def with_scope(p, locale):
    """Fill in a missing scope: the general statement, or a limited one for scoped bases."""
    scope = "Synthetic scope"
    if p["basis"] in ("standard_reference", "regional_variant", "contextual_reading"):
        head, *rest = p.get("locale", locale).split("-")
        tag = "-".join([head.lower()] + [s.upper() if len(s) == 2 else s for s in rest])
        scope = f"General use in {tag}" + (f", context {p['context_id']}" if "context_id" in p else "")
    return {"scope": scope} | p


def record(*prons, id="G50-901", word="mavik", locale="en-US", **extra):
    return {"id": id, "status": "accepted", "orthography": word, "language": "Synthetic", "locale": locale,
            "target_type": "common_word", "context_dependent": False,
            "pronunciations": [with_scope(p, locale) for p in prons or [pron()]],
            "evidence": {"E1": "verified", "E2": "none", "E3": "reviewed", "notes": "Synthetic"},
            "rights": {"redistribution": "cleared", "basis": "Synthetic", "license": "CC-BY-4.0"},
            "review": {"status": "approved", "reviewer_role": "Synthetic", "reviewer_qualification": "Synthetic",
                       "reviewer_independent": True, "reviewed_on": "2026-12-01"},
            "limitations": ["Synthetic"], "verified_on": "2026-12-01", "verification_method": "Synthetic"} | extra


def contextual(*prons, contexts=LEAD, **extra):
    return record(*prons, word=extra.pop("word", "lead"), context_dependent=True,
                  contexts=copy.deepcopy(contexts), **extra)


def reading(ipa, ctx="c1", **extra):
    return pron(ipa, extra.pop("basis", "contextual_reading"), context_id=ctx, **extra)


def render(*records):
    return X.render(list(records), {"license": "CC-BY-4.0"})


def lexicon(*records):
    """{locale: {grapheme: [phonemes]}} for everything the PLS export would write."""
    ns, out = X.PLS_NS, {}
    for name, doc in render(*records).items():
        if name.endswith(".pls"):
            out[name[4:-4]] = {lx.find(f"{{{ns}}}grapheme").text: [p.text for p in lx.iter(f"{{{ns}}}phoneme")]
                               for lx in ET.fromstring(doc.encode())}
    return out


def ssml(*records):
    return {k[5:-5]: v for k, v in render(*records).items() if k.endswith(".ssml")}


class Lexicon(unittest.TestCase):
    def test_scoped_preference_is_never_unconditional(self):
        self.assertEqual(lexicon(record(pron("mavek", "stated_preference"))), {})
        self.assertEqual(lexicon(record(pron(), pron("mavek", "stated_preference"))), {"en-US": {"mavik": ["mavik"]}})

    def test_exonym_is_excluded(self):
        self.assertEqual(lexicon(record(pron("mavek", "exonym_adaptation"))), {})

    def test_contextual_reading_on_plain_record_is_excluded(self):
        self.assertEqual(lexicon(record(pron("mavek", "contextual_reading"))), {})

    def test_any_context_id_is_excluded(self):
        self.assertEqual(lexicon(record(pron(context_id="c1"), contexts=LEAD)), {})

    def test_regional_variant_needs_its_own_locale(self):
        self.assertEqual(lexicon(record(pron("mavek", "regional_variant"))), {})
        self.assertEqual(lexicon(record(pron("mavek", "regional_variant", locale="en-US"))), {})
        self.assertEqual(lexicon(record(pron("mavek", "regional_variant", locale="en-GB"))),
                         {"en-GB": {"mavik": ["mavek"]}})

    def test_untagged_variant_contests_the_standard_form(self):
        self.assertEqual(lexicon(record(pron(), pron("mavek", "regional_variant"))), {})
        self.assertEqual(lexicon(record(), record(pron("mavek", "regional_variant"), id="G50-902")), {})

    def test_two_standard_readings_are_held(self):
        self.assertEqual(lexicon(record(pron(), pron("mavek"))), {})
        self.assertEqual(lexicon(record(), record(pron("mavek"), id="G50-902")), {})

    def test_identical_readings_are_deduplicated(self):
        self.assertEqual(lexicon(record(), record(id="G50-902")), {"en-US": {"mavik": ["mavik"]}})

    def test_homograph_in_another_record_blocks_the_word(self):
        plain = record(pron("mavik"), word="lead")
        for locale in ("en-US", "en-GB"):
            self.assertEqual(lexicon(plain, contextual(reading("mavek"), id="G50-902", locale=locale)), {})

    def test_same_spelling_in_another_language_is_independent(self):
        self.assertEqual(lexicon(record(), record(pron("mavek"), id="G50-902", locale="fr-FR")),
                         {"en-US": {"mavik": ["mavik"]}, "fr-FR": {"mavik": ["mavek"]}})

    def test_letter_case_and_unicode_form_cannot_split_a_collision(self):
        for a, b in (("mavik", "Mavik"), ("mav\u00e9k", "mave\u0301k"), ("mavik", "mavi\u200dk"),
                     ("mavik", "mav\u0131k"), ("ma'vik", "ma\u2019vik")):
            self.assertEqual(lexicon(record(word=a), record(pron("mavek"), id="G50-902", word=b)), {}, (a, b))

    def test_accents_still_distinguish_words(self):
        self.assertEqual(lexicon(record(word="mavek"), record(pron("mavek"), id="G50-902", word="mav\u00e9k")),
                         {"en-US": {"mavek": ["mavik"], "mav\u00e9k": ["mavek"]}})

    def test_locale_case_is_canonical(self):
        self.assertEqual(lexicon(record(locale="EN-us")), {"en-US": {"mavik": ["mavik"]}})
        self.assertEqual(lexicon(record(), record(pron("mavek"), id="G50-902", locale="en-us")), {})

    def test_overlapping_locales_are_held(self):
        for a, b in (("en", "en-US"), ("zh-CN", "zh-Hans-CN")):
            self.assertEqual(lexicon(record(locale=a), record(pron("mavek"), id="G50-902", locale=b)), {}, (a, b))

    def test_partly_specified_locales_can_collide(self):
        def pair(a, b, ipa="mavek"):
            return set(lexicon(record(locale=a), record(pron(ipa), id="G50-902", locale=b)))
        for a, b in (("en-Latn", "en-US"), ("sr-Latn", "sr-RS"), ("es-419", "es-MX"), ("de-1996", "de-AT"),
                     ("en-GB-oxendict", "en-GB-scotland")):
            self.assertEqual(pair(a, b), set(), (a, b))
            self.assertEqual(pair(a, b, "mavik"), {a, b}, "identical forms do not compete")
        for a, b in (("en-US", "en-GB"), ("sr-Latn", "sr-Cyrl"), ("sr-Latn-RS", "sr-Cyrl-RS"), ("en-Latn", "fr-FR")):
            self.assertEqual(pair(a, b), {a, b}, "separate varieties stay independent")

    def test_general_use_must_be_stated_exactly(self):
        for scope in ("Only the bearer X; not a general pronunciation", "General American", "general use in en-US",
                      "General use in en-GB", "General use in en-US, context c1", "General use in en-US (mostly)",
                      "General use in en-US ", "Synthetic software fixture"):
            limited = record(pron(scope=scope))
            self.assertEqual(lexicon(limited), {}, scope)
            competitor = record(pron("mavek"), id="G50-902")
            self.assertEqual(lexicon(limited, competitor), {}, "an unclear form still competes")
        self.assertEqual(lexicon(record(pron(scope="General use in en-US"))), {"en-US": {"mavik": ["mavik"]}})
        held = []
        X.render([record(pron(scope="Only the bearer X"))], {}, held)
        self.assertEqual(held, ["PLS G50-901: general use is not stated in the reviewed scope"])


class Ssml(unittest.TestCase):
    def test_marks_the_whole_word(self):
        ctx = [{"id": "c1", "text": "The leader will lead.", "meaning": "guide"}, LEAD[1]]
        self.assertIn('leader will <phoneme alphabet="ipa" ph="mavik">lead</phoneme>.',
                      ssml(contextual(reading("mavik"), contexts=ctx))["G50-901-c1"])

    def test_competing_readings_are_held(self):
        self.assertEqual(ssml(contextual(reading("mavik"), reading("mavek"))), {})
        self.assertEqual(ssml(contextual(reading("mavik"), reading("mavek", basis="regional_variant"))), {})

    def test_scoped_preference_is_held(self):
        self.assertEqual(ssml(contextual(reading("mavik", basis="stated_preference"))), {})

    def test_records_disagreeing_about_a_sentence_are_all_held(self):
        one = contextual(reading("mavik"))
        for text, meaning in ((LEAD[0]["text"], LEAD[0]["meaning"]), ("please  LEAD the team", "other"),
                              ("They lead us.", "Guide.")):
            other = [{"id": "x9", "text": text, "meaning": meaning}, LEAD[1]]
            for loc in ("en-US", "en-Latn", "en"):
                two = contextual(reading("mavek", "x9"), contexts=other, id="G50-902", locale=loc)
                self.assertEqual(ssml(one, two), {}, (text, loc))
                self.assertEqual(ssml(two, one), {}, (text, loc))
        self.assertEqual(ssml(one, record(pron("mavek"), id="G50-902", word="Lead")), {}, "plain record competes")

    def test_independent_or_agreeing_records_are_kept(self):
        one, both = contextual(reading("mavik")), {"G50-901-c1", "G50-902-c1"}
        other = [{"id": "c1", "text": "The lead pipe.", "meaning": "of metal"}, LEAD[1]]
        self.assertEqual(set(ssml(one, contextual(reading("mavek"), contexts=other, id="G50-902"))), both,
                         "the same context ID is not the same context")
        self.assertEqual(set(ssml(one, contextual(reading("mavik"), id="G50-902"))), both)
        self.assertEqual(set(ssml(one, contextual(reading("mavek"), id="G50-902", locale="en-GB"))), both)

    def test_one_sentence_with_two_meanings_is_held(self):
        ctx = [LEAD[0], LEAD[0] | {"id": "c2", "meaning": "metal"}]
        self.assertEqual(ssml(contextual(reading("mavik"), reading("mavek", "c2"), contexts=ctx)), {})

    def test_general_use_must_be_stated_for_the_context(self):
        for scope in ("Only the bearer X", "General use in en-US", "General use in en-US, context c2"):
            self.assertEqual(ssml(contextual(reading("mavik", scope=scope))), {}, scope)

    def test_other_locale_is_held(self):
        self.assertEqual(ssml(contextual(reading("mavik", locale="en-GB"))), {})
        self.assertIn('xml:lang="en-US"', ssml(contextual(reading("mavik", locale="en-us")))["G50-901-c1"])

    def test_unclear_position_is_held(self):
        for word, text in (("lead", "The leader."), ("lead", "Lead the lead team."), ("lead", "A lead-free pipe."),
                           ("\u6771\u4eac", "\u79c1\u306f\u6771\u4eac\u306b\u4f4f\u3080"),
                           ("\u6771\u4eac", "\u300c\u6771\u4eac\u300d\u306f\u6771\u4eac\u90fd"),
                           ("\u0915", "\u0915\u093f")):
            ctx = [{"id": "c1", "text": text, "meaning": "x"}, {"id": "c2", "text": word, "meaning": "y"}]
            self.assertEqual(ssml(contextual(reading("mavik"), contexts=ctx, word=word)), {}, text)

    def test_delimited_word_in_unspaced_script(self):
        ctx = [{"id": "c1", "text": "\u300c\u6771\u4eac\u300d", "meaning": "x"}, LEAD[1]]
        self.assertIn(">\u6771\u4eac</phoneme>",
                      ssml(contextual(reading("mavik"), contexts=ctx, word="\u6771\u4eac"))["G50-901-c1"])

    def test_missing_target_is_refused(self):
        ctx = [{"id": "c1", "text": "Nothing here.", "meaning": "x"}, LEAD[1]]
        with self.assertRaises(REFUSED):
            ssml(contextual(reading("mavik"), contexts=ctx))
        with self.assertRaises(REFUSED):
            ssml(contextual(reading("mavik", scope="Limited"), contexts=ctx))

    def test_duplicate_context_ids_are_refused(self):
        for other in ("c1", "C1"):
            with self.assertRaises(REFUSED):
                ssml(contextual(reading("mavik"), contexts=[LEAD[0], LEAD[1] | {"id": other}]))


class UnsafeInput(unittest.TestCase):
    def refused(self, *records):
        with self.assertRaises(REFUSED):
            render(*records)

    def test_locales(self):
        for tag in ("../../x", "en/US", "en-US\n", "en\\US", "/etc", "", "en-", "en_US", "\u0435n", "en-x-a"):
            self.refused(record(pron(locale=tag)))
            self.refused(record(locale=tag))

    def test_context_and_record_ids(self):
        for bad in ("../c", "a/b", "c\n", ".", "", "c 1"):
            self.refused(contextual(reading("mavik", bad), contexts=[LEAD[0] | {"id": bad}, LEAD[1]]))
            self.refused(record(id=bad))
        self.refused(record(), record(word="other"))
        self.refused(record(pron(context_id="nope")))

    def test_non_accepted_status(self):
        for status in ("candidate", "unresolved", "replaced", "synthetic_fixture"):
            self.refused(record(status=status))

    def test_placeholder_transcriptions(self):
        for ipa in ("TODO", "todo", "PLACEHOLDER-NOT-IPA", "<IPA>", " ", "?", "n/a", "10:30", "/mavik/", "mavik ",
                    "ma, me", "\u02c8", "\u6587\u5b57", "\U0001f600"):
            self.assertIsNotNone(X.ipa_problem(ipa), ipa)
            self.refused(record(pron(ipa)))

    def test_ipa_symbols_are_not_rejected(self):
        for ipa in ("\u02c8fo\u028at\u0259\u0261r\u00e6f", "l\u025bd", "ma\u02e5\u02e9", "\u01c3\u02b0a", "s\u0303\u0153",
                    "t\u0361\u0283a.\u03b8\u03b2\u03c7", "le\u203fami"):
            self.assertIsNone(X.ipa_problem(ipa), ipa)

    def test_control_characters(self):
        self.refused(record(word="ma\x00vik"))

    def test_output_keys(self):
        for key in ("../x", "/x", "a/../b", "a//b", "a/b/c", "a\\b", ".hidden", "a/.", "x\n"):
            with self.assertRaises(REFUSED):
                X.check_paths({key: ""})
        with self.assertRaises(REFUSED):
            X.add({"pls/a.pls": ""}, "pls/A.pls", "")

    def test_held_forms_are_reported_without_content(self):
        held = [[], []]
        for h in held:
            X.render([record(pron("mavek", "stated_preference"))], {}, h)
        self.assertEqual(held[0], held[1])
        self.assertEqual(held[0], ["PLS G50-901: stated_preference is not an unconditional pronunciation"])


class ErrorRecords(unittest.TestCase):
    REC = {"schema_version": "1.1", "record_kind": "observation", "error_type": "orthoepical_error",
           "subtypes": ["phonemic_deviation"], "locale": "en-US", "target": "mavik", "context": "A mavik.",
           "accepted_ipa": ["mavik"], "observed_ipa": "mavuk", "assessment": "confirmed",
           "reference": {"basis": "linguistic_reference", "source": "Synthetic source", "scope": "Synthetic scope"},
           "observation_evidence": "Synthetic log"}

    def problems(self, accepted_records=(), **changes):
        rec = self.REC | changes
        self.assertEqual(list(V.validator("terminology/error-record.schema.json").iter_errors(rec)), [])
        return V.error_record_problems(rec, accepted_records)

    def test_valid_records(self):
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.problems([record()], reference_record="G50-901"), [])
        self.assertEqual(self.problems(assessment="unresolved", observed_ipa="mavik"), [])

    def test_placeholders(self):
        for bad in ("TODO", " ", "<IPA>"):
            self.assertTrue(self.problems(accepted_ipa=[bad]))
            self.assertTrue(self.problems(observed_ipa=bad))
            self.assertTrue(self.problems(accepted_ipa=[bad], assessment="unresolved"))
        self.assertTrue(self.problems(observation_evidence="<path>"))
        self.assertTrue(self.problems(reference=self.REC["reference"] | {"source": " "}))

    def test_accepted_variant_is_not_an_error(self):
        self.assertTrue(self.problems(observed_ipa="/mavik/"))
        self.assertTrue(self.problems([record(pron(), pron("mavuk", "regional_variant"))],
                                      reference_record="G50-901"))

    def test_reference_record_must_support_the_claim(self):
        self.assertTrue(self.problems(reference_record="G50-999"))
        self.assertTrue(self.problems([record(status="unresolved")], reference_record="G50-901"))
        self.assertTrue(self.problems([record(word="other")], reference_record="G50-901"))
        self.assertTrue(self.problems([record(pron("mavek"))], reference_record="G50-901"))

    def test_reference_must_fit_locale_scope_and_context(self):
        def bad(*prons, **changes):
            return self.problems([record(*prons)], reference_record="G50-901", **changes)
        self.assertTrue(bad(pron(locale="en-GB")), "other locale")
        self.assertTrue(bad(pron("mavek"), pron(locale="en-GB")), "no union across locales")
        self.assertTrue(bad(pron(scope="Only the bearer X")), "limited scope")
        self.assertTrue(bad(pron(basis="regional_variant")), "variant without its own locale")
        self.assertTrue(bad(pron(basis="stated_preference")), "preference is not general")
        self.assertTrue(self.problems([record(word="Mavik")], reference_record="G50-901"), "similar is not equal")
        self.assertTrue(self.problems([record(), record()], reference_record="G50-901"), "ambiguous reference")
        self.assertTrue(self.problems(locale="en_US"))
        self.assertEqual(self.problems([record(locale="en-us")], reference_record="G50-901"), [])
        self.assertEqual(bad(pron(), pron("mavuk", locale="en-GB")), [], "a form from another locale is no variant")

    def test_scoped_preference_supports_only_its_own_scope(self):
        ref = [record(pron("mavuk"), pron(basis="stated_preference", scope="Bearer X"))]
        quoted = {"basis": "explicit_preference", "source": "Synthetic source", "scope": "Bearer X"}
        self.assertEqual(self.problems(ref, reference_record="G50-901", reference=quoted), [])
        for change in ({"scope": "Bearer Y"}, {"basis": "linguistic_reference"}):
            self.assertTrue(self.problems(ref, reference_record="G50-901", reference=quoted | change))

    def test_contextual_reference_needs_the_same_sentence(self):
        ref = [contextual(reading("mavik"), reading("mavuk", "c2"))]
        use = {"target": "lead", "reference_record": "G50-901"}
        self.assertEqual(self.problems(ref, context=LEAD[0]["text"], **use), [])
        for sentence in (LEAD[1]["text"], "Another lead."):
            self.assertTrue(self.problems(ref, context=sentence, **use), sentence)
        self.assertTrue(self.problems([contextual(pron())], context=LEAD[0]["text"], **use), "no context given")


class Release(unittest.TestCase):
    """The real command line, on a temporary copy of the repository."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.outer = Path(tmp.name).resolve()
        self.repo = self.outer / "repo"
        shutil.copytree(ROOT, self.repo, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
        self.exports = self.repo / "data/exports"

    def python(self, *args, **env):
        return subprocess.run([sys.executable, *args], cwd=self.repo, capture_output=True, text=True, timeout=120,
                              env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"} | env)

    def release(self, *records, **changes):
        path = self.repo / "data/reference/global-seed.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data |= {"records": list(records), "status": "released", "license": "CC-BY-4.0"} | changes
        path.write_text(json.dumps(data), encoding="utf-8")
        return self.python("scripts/export_dataset.py")

    def valid(self):
        code = "import sys; sys.path.insert(0, 'scripts'); import validate_data; validate_data.run_checks()"
        return self.python("-c", code).returncode == 0

    def tree(self):
        return {p.relative_to(self.outer).as_posix(): p.read_bytes() for p in self.outer.rglob("*")
                if p.is_file() and (self.repo not in p.parents or self.exports in p.parents)}

    def assert_refused(self, result, before):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.tree(), before, "a refused export wrote files")

    def test_release_is_complete_repeatable_and_valid(self):
        self.assertTrue(self.valid())
        r = self.release(record(), record(pron("mavek", "stated_preference"), id="G50-902", word="other"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("HELD PLS G50-902", r.stdout)
        self.assertTrue(self.valid())
        before = self.tree()
        self.assertEqual(self.python("scripts/export_dataset.py").returncode, 0)
        self.assertEqual(self.tree(), before)

    def test_bad_input_writes_nothing(self):
        before = self.tree()
        nested = record()
        nested["rights"]["redistribution"] = "unresolved"
        unreviewed = record()
        unreviewed["evidence"]["E3"] = "pending"
        for bad in (record(pron(locale="../../../../escape")), record(pron("TODO")), record(status="unresolved"),
                    record(pron(source_ids=["SRC-999"])), record(id="G50-001"), nested, unreviewed,
                    record(pron(scope="<scope>")), dict(ErrorRecords.REC)):
            self.assert_refused(self.release(record(id="G50-903"), bad), before)
        for change in ({"version": "../../../escape"}, {"version": "1.0"}, {"version": "0.1.0\n"},
                       {"status": "not_released"}, {"license": None}, {"license": " "}):
            self.assert_refused(self.release(record(), **change), before)

    def test_altered_stale_and_orphan_exports_fail(self):
        self.assertEqual(self.release(record()).returncode, 0)
        csv = next(self.exports.glob("*/records.csv"))
        good = csv.read_bytes()
        csv.write_bytes(good + b"x")
        self.assertFalse(self.valid(), "altered")
        csv.write_bytes(good)
        for rel in ("0.0.9/records.csv", "note.txt", f"{csv.parent.name}/pls/xx.pls", "0.0.9/.gitkeep"):
            extra = self.exports / rel
            extra.parent.mkdir(exist_ok=True)
            extra.write_text("stale")
            self.assertFalse(self.valid(), rel)
            self.assertNotEqual(self.python("scripts/export_dataset.py").returncode, 0, rel)
            self.assertTrue(extra.is_file(), "stale files must never be deleted automatically")
            extra.unlink()
            if not any(extra.parent.iterdir()):
                extra.parent.rmdir()
        self.assertTrue(self.valid())
        csv.unlink()
        self.assertFalse(self.valid(), "missing")

    def test_no_release_means_no_exports(self):
        (self.exports / ".gitkeep").write_text("data")
        self.assertFalse(self.valid())
        (self.exports / ".gitkeep").write_text("")
        (self.exports / "x.pls").write_text("x")
        self.assertFalse(self.valid())

    def test_empty_release_checks_the_tree_and_the_registry(self):
        r = self.python("scripts/export_dataset.py")
        self.assertEqual((r.returncode, "nothing released" in r.stdout), (0, True), r.stderr)
        for rel in ("stale.pls", "0.0.9/pls/en-US.pls"):
            stale = self.exports / rel
            stale.parent.mkdir(parents=True, exist_ok=True)
            stale.write_text("stale")
            before = self.tree()
            self.assert_refused(self.python("scripts/export_dataset.py"), before)
            shutil.rmtree(self.exports)
            self.exports.mkdir()
            (self.exports / ".gitkeep").touch()
        for change in ({"status": "released"}, {"license": "CC-BY-4.0"}, {"version": "../x"}):
            self.assert_refused(self.release(**({"status": "not_released", "license": None} | change)), self.tree())

    def test_release_checks_the_source_and_candidate_registries(self):
        def edit(rel, change):
            path = self.repo / rel
            original = path.read_text(encoding="utf-8")
            data = json.loads(original)
            change(data)
            path.write_text(json.dumps(data), encoding="utf-8")
            return lambda: path.write_text(original, encoding="utf-8")
        sources, research = "data/sources/source-manifest.json", "data/candidates/global-seed-candidates.json"
        before = self.tree()
        for rel, change in (
                (sources, lambda d: d["sources"][3].update(redistributed=True)),
                (sources, lambda d: d["sources"][3].pop("redistributed")),
                (sources, lambda d: d["sources"].append(d["sources"][0])),
                (sources, lambda d: d["sources"][0].update(id="bad")),
                (sources, lambda d: d["sources"][0].pop("terms")),
                (research, lambda d: d["records"].append(d["records"][0])),
                (research, lambda d: d["records"][0].update(research_source_ids=["SRC-999"])),
                (research, lambda d: d["records"][0].update(pronunciations=[pron(scope="x")])),
                (research, lambda d: d["records"].append(record(id="G50-950")))):
            restore = edit(rel, change)
            self.assert_refused(self.release(record()), before)
            self.assert_refused(self.release(status="not_released", license=None), before)
            restore()
        self.assertEqual(self.release(record()).returncode, 0)

    def test_new_version_beside_old_release_is_held(self):
        self.assertEqual(self.release(record()).returncode, 0)
        before = self.tree()
        self.assert_refused(self.release(record(), version="0.2.0"), before)
        self.assert_refused(self.release(record(pron("mavek"))), before)

    def test_symbolic_links_are_refused(self):
        outside = self.outer / "outside"
        outside.mkdir()
        (self.exports / "0.1.0").symlink_to(outside, target_is_directory=True)
        self.assert_refused(self.release(record()), self.tree())
        (self.exports / "0.1.0").unlink()
        shutil.rmtree(self.exports)
        (outside / ".gitkeep").write_text("")
        self.exports.symlink_to(outside, target_is_directory=True)
        self.assertNotEqual(self.python("scripts/export_dataset.py").returncode, 0)
        self.assertEqual([p.name for p in outside.iterdir()], [".gitkeep"])

    def test_linked_export_file_fails_even_with_identical_content(self):
        self.assertEqual(self.release(record()).returncode, 0)
        csv = next(self.exports.glob("*/records.csv"))
        moved = self.outer / "records.csv"
        csv.rename(moved)
        csv.symlink_to(moved)
        self.assertFalse(self.valid())

    def test_test_mode_never_overwrites_or_enters_the_repository(self):
        full = self.outer / "full"
        full.mkdir()
        (full / "keep").write_text("keep")
        (self.outer / "link").symlink_to(self.repo, target_is_directory=True)
        before = self.tree()
        for out in (full, self.repo / "x", self.outer / "link/x"):
            self.assert_refused(self.python("scripts/export_dataset.py", "--test", str(out)), before)

    def test_disabled_assertions_fail_closed(self):
        # Import only: running the validator here would run these tests again.
        code = "import sys; sys.path.insert(0, 'scripts'); import validate_data"
        self.assertEqual(self.python("-c", code).returncode, 0)
        self.assertNotEqual(self.python("-O", "-c", code).returncode, 0)
        self.assertNotEqual(self.python("-c", code, PYTHONOPTIMIZE="1").returncode, 0)


def run():
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=1).run(suite)
    return result.wasSuccessful() and result.testsRun > 0


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
