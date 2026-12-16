import unittest
import numpy as np
import pandas as pd

from sudokleanse.gridblanks import GridBlanks


class TestGridBlanks(unittest.TestCase):
    """Unit tests for the GridBlanks missing-value handler."""

    def setUp(self):
        self.df_numeric = pd.DataFrame(
            {
                "a": [10.0, 20.0, np.nan, 40.0],
                "b": [1.0, np.nan, 3.0, 3.0],
            }
        )
        self.df_mixed = pd.DataFrame(
            {
                "num": [10.0, np.nan, 30.0, 40.0],
                "cat": ["x", "y", np.nan, "x"],
            }
        )

    def test_init_default_strategy(self):
        cleaner = GridBlanks(self.df_numeric)
        self.assertEqual(cleaner.strategy, "median")

    def test_init_case_insensitive_strategy(self):
        cleaner = GridBlanks(self.df_numeric, strategy="MEDIAN")
        self.assertEqual(cleaner.strategy, "median")

    def test_init_invalid_data_raises_type_error(self):
        with self.assertRaises(TypeError):
            GridBlanks([1, 2, 3])

    def test_invalid_strategy_raises_value_error(self):
        with self.assertRaises(ValueError):
            GridBlanks(self.df_numeric, strategy="zero")
        with self.assertRaises(ValueError):
            GridBlanks(self.df_numeric, strategy=123)

        cleaner = GridBlanks(self.df_numeric)
        with self.assertRaises(ValueError):
            cleaner.strategy = "invalid"

    def test_data_is_copied_not_mutated(self):
        original = self.df_numeric.copy()
        cleaner = GridBlanks(self.df_numeric, strategy="mean")
        cleaner.clean()
        pd.testing.assert_frame_equal(self.df_numeric, original)

    def test_set_data_replaces_and_validates(self):
        cleaner = GridBlanks(self.df_numeric)
        new_df = pd.DataFrame({"x": [1, 2, 3]})
        cleaner.set_data(new_df)
        self.assertEqual(len(cleaner), 3)
        pd.testing.assert_frame_equal(cleaner.data, new_df)

        with self.assertRaises(TypeError):
            cleaner.set_data("not a dataframe")

    def test_repr_and_len(self):
        cleaner = GridBlanks(self.df_numeric)
        self.assertEqual(repr(cleaner), "GridBlanks(rows=4, cols=2)")
        self.assertEqual(len(cleaner), 4)

    def test_detect_counts_blanks_per_column(self):
        cleaner = GridBlanks(self.df_numeric)
        self.assertEqual(cleaner.detect(), {"a": 1, "b": 1})

    def test_detect_clean_dataframe_returns_zeros(self):
        clean_df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
        cleaner = GridBlanks(clean_df)
        self.assertEqual(cleaner.detect(), {"a": 0, "b": 0})

    def test_clean_mean_fills_numeric_only(self):
        cleaner = GridBlanks(self.df_mixed, strategy="mean")
        result = cleaner.clean()
        expected_mean = (10.0 + 30.0 + 40.0) / 3
        self.assertAlmostEqual(result.loc[1, "num"], expected_mean)
        self.assertTrue(pd.isna(result.loc[2, "cat"]))
        self.assertEqual(cleaner.detect(), {"num": 0, "cat": 1})

    def test_clean_median_fills_numeric_only(self):
        cleaner = GridBlanks(self.df_numeric, strategy="median")
        result = cleaner.clean()
        self.assertAlmostEqual(result.loc[2, "a"], 20.0)
        self.assertAlmostEqual(result.loc[1, "b"], 3.0)
        self.assertEqual(cleaner.detect(), {"a": 0, "b": 0})

    def test_clean_mode_fills_numeric_and_categorical(self):
        cleaner = GridBlanks(self.df_mixed, strategy="mode")
        result = cleaner.clean()
        self.assertEqual(result.loc[2, "cat"], "x")
        self.assertFalse(result.isna().any().any())
        self.assertEqual(cleaner.detect(), {"num": 0, "cat": 0})

    def test_clean_mode_all_nan_column_stays_nan(self):
        df_all_nan = pd.DataFrame({"a": [np.nan, np.nan], "b": [1, 2]})
        cleaner = GridBlanks(df_all_nan, strategy="mode")
        result = cleaner.clean()
        self.assertTrue(result["a"].isna().all())

    def test_clean_drop_removes_rows_with_blanks(self):
        cleaner = GridBlanks(self.df_numeric, strategy="drop")
        result = cleaner.clean()
        self.assertEqual(len(result), 2)
        self.assertEqual(len(cleaner), 2)
        self.assertEqual(cleaner.detect(), {"a": 0, "b": 0})


if __name__ == "__main__":
    unittest.main()
