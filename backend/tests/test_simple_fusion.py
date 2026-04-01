import unittest

from backend.app.fusion.simple_fusion import SimpleFusion


class TestSimpleFusion(unittest.TestCase):

    def test_weighted_concat_includes_weights_and_scores(self) -> None:
        fusion = SimpleFusion(strategy="weighted_concat")

        # Updated structure (matches new engine output)
        dimension_results = {
            "a": {
                "representation": {
                    "data": {
                        "value": {"summary": "test"},
                        "confidence": 0.5,
                        "explanation": "test explanation"
                    }
                },
                "agent_outputs": {"agent1": "hello"}
            },
            "b": {
                "representation": {
                    "data": {
                        "value": {"summary": "test2"},
                        "confidence": 0.8,
                        "explanation": "test explanation"
                    }
                },
                "agent_outputs": {"agent1": "world"}
            },
        }

        weights = {"a": 0.25, "b": 0.75}

        out = fusion.fuse(dimension_results, weights)

        # ✅ Updated checks (uppercase + richer format)
        self.assertIn("[A | weight=0.25", out["final_output"])
        self.assertIn("[B | weight=0.75", out["final_output"])

        # ✅ Check confidence + score presence
        self.assertIn("confidence=0.50", out["final_output"])
        self.assertIn("confidence=0.80", out["final_output"])

        # ✅ Check agent output still included
        self.assertIn("hello", out["final_output"])
        self.assertIn("world", out["final_output"])

        # ✅ Updated explanation check
        self.assertIn("weighted concatenation", out["explanation"].lower())
        self.assertIn("confidence-aware", out["explanation"].lower())

        # ✅ Metadata check
        self.assertIn("fusion_meta", out)
        self.assertEqual(out["fusion_meta"]["strategy"], "weighted_concat")


if __name__ == "__main__":
    unittest.main()