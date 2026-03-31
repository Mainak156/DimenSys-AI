import unittest


from backend.app.fusion.simple_fusion import SimpleFusion


class TestSimpleFusion(unittest.TestCase):
    def test_weighted_concat_includes_weights(self) -> None:
        fusion = SimpleFusion(strategy="weighted_concat")
        dimension_results = {
            "a": {"agent_outputs": {"agent1": "hello"}},
            "b": {"agent_outputs": {"agent1": "world"}},
        }
        weights = {"a": 0.25, "b": 0.75}

        out = fusion.fuse(dimension_results, weights)
        self.assertIn("[a | weight=0.25]", out["final_output"])
        self.assertIn("[b | weight=0.75]", out["final_output"])
        self.assertIn("Fusion via weighted concatenation", out["explanation"])


if __name__ == "__main__":
    unittest.main()

