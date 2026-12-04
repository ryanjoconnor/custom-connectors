"""Tests for analytics_filter.py. Written for this excerpt; the production connector has none (see the README)."""
import unittest

from analytics_filter import _filter_expr


def f(name, value, mt):
    return {"filter": {"fieldName": name, "stringFilter": {"value": value, "matchType": mt}}}


class FilterExpr(unittest.TestCase):
    def test_exact_and_contains(self):
        # GUARDS: "==" and "=~" being swapped, which returns plausible but wrong numbers.
        self.assertEqual(_filter_expr(["country==Canada"]), f("country", "Canada", "EXACT"))
        self.assertEqual(_filter_expr(["pagePath=~/champions"]), f("pagePath", "/champions", "CONTAINS"))

    def test_contains_is_checked_first(self):
        # GUARDS: a value that itself contains "==" being split in the wrong place.
        self.assertEqual(_filter_expr(["pageLocation=~?a==b"]), f("pageLocation", "?a==b", "CONTAINS"))

    def test_several_filters_all_apply(self):
        # GUARDS: a second filter silently ignored, so a report covers more than it says.
        got = _filter_expr(["country==Canada", " sessionSource =~ linkedin "])
        self.assertEqual(got, {"andGroup": {"expressions": [f("country", "Canada", "EXACT"),
                                                            f("sessionSource", "linkedin", "CONTAINS")]}})

    def test_no_filters_means_no_filter(self):
        # GUARDS: an empty filter object that the Data API rejects.
        self.assertIsNone(_filter_expr([]))

    def test_anything_else_is_refused(self):
        # GUARDS: a typo such as "country=Canada" running unfiltered instead of failing.
        with self.assertRaises(ValueError):
            _filter_expr(["country=Canada"])


if __name__ == "__main__":
    unittest.main()
