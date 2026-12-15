"""Checker regression tests; expected answers are a synthetic positive control."""
import copy
import pathlib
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


if __name__ == "__main__":
    unittest.main()
