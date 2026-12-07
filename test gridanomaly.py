"""Unit tests for GridAnomaly (outlier detection and handling).

Run from the main Sudokleanse folder:
    python -m unittest discover -v
"""

import unittest

import pandas as pd

from sudokleanse.gridanomaly import GridAnomaly


def make_df():
    """Return a small DataFrame where 400 is the only outlier in 'age'."""
    return pd.DataFrame({
        "age": [25, 27, 29, 31, 33, 35, 37, 400],
        "name": ["a", "b", "c", "d", "e", "f", "g", "h"],
    })


class TestGridAnomalyInit(unittest.TestCase):
    """Tests for creating a GridAnomaly and validating its settings."""

    def test_defaults(self):
        cleaner = GridAnomaly(make_df())
        self.assertEqual(cleaner.method, "iqr")
        self.assertEqual(cleaner.action, "cap")
        self.assertEqual(cleaner.threshold, 1.5)

    def test_default_threshold_for_zscore_is_3(self):
        cleaner = GridAnomaly(make_df(), method="zscore")
        self.assertEqual(cleaner.threshold, 3)

    def test_custom_threshold_is_kept(self):
        cleaner = GridAnomaly(make_df(), threshold=2.5)
        self.assertEqual(cleaner.threshold, 2.5)

    def test_non_dataframe_raises_type_error(self):
        with self.assertRaises(TypeError):
            GridAnomaly([1, 2, 3])

    def test_invalid_method_raises_value_error(self):
        with self.assertRaises(ValueError):
            GridAnomaly(make_df(), method="median")

    def test_invalid_action_raises_value_error(self):
        with self.assertRaises(ValueError):
            GridAnomaly(make_df(), action="delete")

    def test_zero_threshold_raises_value_error(self):
        with self.assertRaises(ValueError):
            GridAnomaly(make_df(), threshold=0)

    def test_negative_threshold_raises_value_error(self):
        with self.assertRaises(ValueError):
            GridAnomaly(make_df(), threshold=-1)

    def test_text_threshold_raises_value_error(self):
        with self.assertRaises(ValueError):
            GridAnomaly(make_df(), threshold="high")


class TestGridAnomalySetters(unittest.TestCase):
    """Tests for the property setters (encapsulation)."""

    def setUp(self):
        self.cleaner = GridAnomaly(make_df())

    def test_set_method(self):
        self.cleaner.method = "zscore"
        self.assertEqual(self.cleaner.method, "zscore")

    def test_set_action(self):
        self.cleaner.action = "remove"
        self.assertEqual(self.cleaner.action, "remove")

    def test_set_threshold(self):
        self.cleaner.threshold = 3
        self.assertEqual(self.cleaner.threshold, 3)

    def test_set_invalid_method_raises(self):
        with self.assertRaises(ValueError):
            self.cleaner.method = "bad"

    def test_set_none_threshold_goes_back_to_default(self):
        self.cleaner.threshold = 5
        self.cleaner.threshold = None
        self.assertEqual(self.cleaner.threshold, 1.5)


class TestGridAnomalyDetect(unittest.TestCase):
    """Tests for detect()."""

    def test_iqr_finds_the_outlier(self):
        found = GridAnomaly(make_df()).detect()
        self.assertEqual(found["age"], [400])

    def test_detect_ignores_text_columns(self):
        found = GridAnomaly(make_df()).detect()
        self.assertNotIn("name", found)

    def test_zscore_finds_the_outlier(self):
        found = GridAnomaly(make_df(), method="zscore", threshold=2).detect()
        self.assertEqual(found["age"], [400])

    def test_no_outliers_returns_empty_list(self):
        df = pd.DataFrame({"x": [10, 11, 12, 13, 14, 15]})
        self.assertEqual(GridAnomaly(df).detect(), {"x": []})

    def test_bigger_threshold_finds_fewer_outliers(self):
        found = GridAnomaly(make_df(), threshold=100).detect()
        self.assertEqual(found["age"], [])

    def test_detect_does_not_change_the_data(self):
        cleaner = GridAnomaly(make_df())
        cleaner.detect()
        self.assertEqual(len(cleaner), 8)
        self.assertIn(400, cleaner.data["age"].tolist())


class TestGridAnomalyClean(unittest.TestCase):
    """Tests for clean() with the 'cap' and 'remove' actions."""

    def test_cap_keeps_all_rows(self):
        result = GridAnomaly(make_df(), action="cap").clean()
        self.assertEqual(len(result), 8)

    def test_cap_lowers_the_outlier_to_the_upper_bound(self):
        result = GridAnomaly(make_df(), action="cap").clean()
        self.assertAlmostEqual(result["age"].max(), 46.0)

    def test_cap_leaves_normal_values_unchanged(self):
        result = GridAnomaly(make_df(), action="cap").clean()
        self.assertEqual(result["age"].tolist()[:7], [25, 27, 29, 31, 33, 35, 37])

    def test_remove_drops_the_outlier_row(self):
        result = GridAnomaly(make_df(), action="remove").clean()
        self.assertEqual(len(result), 7)
        self.assertNotIn(400, result["age"].tolist())

    def test_clean_returns_a_dataframe(self):
        result = GridAnomaly(make_df()).clean()
        self.assertIsInstance(result, pd.DataFrame)

    def test_clean_saves_result_in_data(self):
        cleaner = GridAnomaly(make_df(), action="remove")
        result = cleaner.clean()
        self.assertTrue(cleaner.data.equals(result))

    def test_clean_leaves_text_columns_alone(self):
        result = GridAnomaly(make_df(), action="cap").clean()
        self.assertEqual(result["name"].tolist(), list("abcdefgh"))

    def test_no_outliers_means_no_change(self):
        df = pd.DataFrame({"x": [10, 11, 12, 13, 14, 15]})
        result = GridAnomaly(df, action="remove").clean()
        self.assertTrue(result.equals(df))

    def test_original_dataframe_is_not_changed(self):
        df = make_df()
        GridAnomaly(df, action="remove").clean()
        self.assertEqual(len(df), 8)

    def test_no_outliers_left_after_clean(self):
        cleaner = GridAnomaly(make_df(), action="remove")
        cleaner.clean()
        self.assertEqual(cleaner.detect()["age"], [])


class TestGridAnomalyInherited(unittest.TestCase):
    """Tests for methods inherited from SudoCleaner."""

    def test_len_returns_number_of_rows(self):
        self.assertEqual(len(GridAnomaly(make_df())), 8)

    def test_repr(self):
        self.assertEqual(repr(GridAnomaly(make_df())), "GridAnomaly(rows=8, cols=2)")

    def test_set_data_replaces_the_data(self):
        cleaner = GridAnomaly(make_df())
        cleaner.set_data(pd.DataFrame({"x": [1, 2, 3]}))
        self.assertEqual(len(cleaner), 3)

    def test_set_data_rejects_non_dataframe(self):
        cleaner = GridAnomaly(make_df())
        with self.assertRaises(TypeError):
            cleaner.set_data("not a dataframe")


if __name__ == "__main__":
    unittest.main()
