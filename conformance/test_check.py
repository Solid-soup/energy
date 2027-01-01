"""Checker regression tests; expected answers are a synthetic positive control."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from check import check, load_fixtures

ROOT = pathlib.Path(__file__).resolve().parent.parent / "fixtures"


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.cases = load_fixtures(ROOT)
        self.results = {c["case_id"]: copy.deepcopy(c["expected"])
                        for c in self.cases}

    def test_all_reference_answers(self):
        self.assertEqual(check(self.cases, self.results), [])

    def test_false_as_zero(self):
        self.results["advice/client-instrument-FORBIDDEN"]["constructible"] = 0
        self.assertTrue(check(self.cases, self.results))

    def test_true_as_one(self):
        self.results["admit/method-note"]["admitted"] = 1
        self.assertTrue(check(self.cases, self.results))

    def test_explicit_null_required(self):
        self.results["admit/method-note"].pop("reason")
        self.assertTrue(check(self.cases, self.results))

    def test_optional_stale_when_expected(self):
        self.results["admit/method-note"]["stale"] = 0
        self.assertTrue(check(self.cases, self.results))

    def test_optional_and_extra_fields(self):
        self.results["reject/no-registered-judge"]["stale"] = False
        self.results["admit/method-note"]["extra"] = "diagnostic"
        self.assertEqual(check(self.cases, self.results), [])

    def test_missing_case(self):
        self.results.pop("admit/method-note")
        self.assertTrue(check(self.cases, self.results))

    def test_non_object_case(self):
        for value in ([], 0, "text", True, None):
            with self.subTest(value=value):
                self.results["admit/method-note"] = value
                self.assertTrue(check(self.cases, self.results))

    def test_non_object_root(self):
        for value in ([], 0, "text", True, None):
            with self.subTest(value=value):
                self.assertTrue(check(self.cases, value))


    def test_cli_rejects_ambiguous_or_nonfinite_json(self):
        valid = json.dumps(self.results)
        cid = "advice/client-instrument-FORBIDDEN"
        bad = {
            "duplicate-case": '{"' + cid + '":{"constructible":true},' + valid[1:],
            "duplicate-field": valid.replace(
                '"constructible": false', '"constructible": true, "constructible": false', 1),
            "duplicate-wrapper": '{"results":' + valid + ',"results":' + valid + '}',
            "NaN": valid[:-1] + ', "diagnostic": NaN}',
            "Infinity": valid[:-1] + ', "diagnostic": Infinity}',
            "overflow": valid[:-1] + ', "diagnostic": 1e999}',
            "syntax": valid[:-1],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "results.json"
            for name, payload in bad.items():
                with self.subTest(name=name):
                    path.write_text(payload, encoding="utf-8")
                    run = subprocess.run(
                        [sys.executable, str(ROOT.parent / "conformance/check.py"),
                         "--fixtures", str(ROOT), "--results", str(path)],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(run.returncode, 1)
                    self.assertIn("CONFORMANCE FAILED", run.stdout)
                    self.assertNotIn("Traceback", run.stderr)
            for payload in (valid, '{"results":' + valid + ',"diagnostic":1.5}'):
                path.write_text(payload, encoding="utf-8")
                run = subprocess.run(
                    [sys.executable, str(ROOT.parent / "conformance/check.py"),
                     "--fixtures", str(ROOT), "--results", str(path)],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(run.returncode, 0)


if __name__ == "__main__":
    unittest.main()
