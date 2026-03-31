import unittest


from backend.app.dimensions.abstract_analysis import AbstractAnalysisDimension
from backend.app.dimensions.pattern_analysis import PatternAnalysisDimension


class TestDimensions(unittest.TestCase):
    def test_abstract_analysis_shape(self) -> None:
        dim = AbstractAnalysisDimension(max_bullets=3)
        x = "Explain test flakiness in CI. Reduce flakiness by retrying tests. Test flakiness is caused by race conditions."
        out = dim.transform(x)

        self.assertIn("summary", out)
        self.assertTrue(isinstance(out["summary"], str))
        self.assertIn("bullets", out)
        self.assertTrue(isinstance(out["bullets"], list))
        self.assertLessEqual(len(out["bullets"]), 3)
        self.assertTrue(all(isinstance(b, str) for b in out["bullets"]))
        self.assertIn("source_text_preview", out)

        # Bullets are created with a simple deterministic template.
        if out["bullets"]:
            self.assertTrue(all(b.startswith("Focus on ") for b in out["bullets"]))

    def test_pattern_analysis_shape(self) -> None:
        dim = PatternAnalysisDimension(top_k=5)
        x = "Explain why test flakiness happens in CI and how to reduce it."
        out = dim.transform(x)

        self.assertIn("keywords", out)
        self.assertTrue(isinstance(out["keywords"], list))
        self.assertLessEqual(len(out["keywords"]), 5)
        self.assertTrue(all(isinstance(k, str) for k in out["keywords"]))

        self.assertIn("pattern_summary", out)
        self.assertIn("instruction-like", out["pattern_summary"])

        self.assertIn("source_text_preview", out)


if __name__ == "__main__":
    unittest.main()

