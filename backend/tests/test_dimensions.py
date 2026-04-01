import unittest

from backend.app.dimensions.abstract_analysis import AbstractAnalysisDimension
from backend.app.dimensions.pattern_analysis import PatternAnalysisDimension


class TestDimensions(unittest.TestCase):

    def test_abstract_analysis_structure(self) -> None:
        dim = AbstractAnalysisDimension(max_bullets=3)

        x = "Explain test flakiness in CI. Reduce flakiness by retrying tests."
        out = dim.transform(x)

        # NEW STRUCTURE
        self.assertIn("value", out)
        self.assertIn("confidence", out)
        self.assertIn("explanation", out)
        self.assertIn("meta", out)

        value = out["value"]

        self.assertIn("summary", value)
        self.assertIsInstance(value["summary"], str)

        self.assertIn("bullets", value)
        self.assertIsInstance(value["bullets"], list)
        self.assertLessEqual(len(value["bullets"]), 3)

        if value["bullets"]:
            self.assertTrue(all(b.startswith("Focus on ") for b in value["bullets"]))

        self.assertGreaterEqual(out["confidence"], 0)
        self.assertLessEqual(out["confidence"], 1)

    def test_pattern_analysis_structure(self) -> None:
        dim = PatternAnalysisDimension(top_k=5)

        x = "Explain why test flakiness happens in CI and how to reduce it."
        out = dim.transform(x)

        # NEW STRUCTURE
        self.assertIn("value", out)
        self.assertIn("confidence", out)
        self.assertIn("explanation", out)
        self.assertIn("meta", out)

        value = out["value"]

        self.assertIn("keywords", value)
        self.assertIsInstance(value["keywords"], list)
        self.assertLessEqual(len(value["keywords"]), 5)

        self.assertIn("pattern_type", value)
        self.assertIn("instruction-like", value["pattern_type"])


if __name__ == "__main__":
    unittest.main()