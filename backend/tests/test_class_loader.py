import unittest


from backend.app.core.class_loader import load_class


class TestClassLoader(unittest.TestCase):
    def test_loads_known_dimension_class(self) -> None:
        cls = load_class("backend.app.dimensions.abstract_analysis.AbstractAnalysisDimension")
        self.assertTrue(hasattr(cls, "transform"))

    def test_invalid_class_path_raises(self) -> None:
        with self.assertRaises(ModuleNotFoundError):
            load_class("not.a.valid.path")

        with self.assertRaises(ValueError):
            load_class("missing_module_or_dot")


if __name__ == "__main__":
    unittest.main()

