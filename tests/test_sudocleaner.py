"""Unit tests for DokuCleaner (the full cleaning pipeline in sudocleaner.py).

Run from the main Sudokleanse folder:
    python -m unittest discover -s tests -v
"""

import unittest

import pandas as pd

from sudokleanse.puzzlereport import PuzzleReport
from sudokleanse.sudocleaner import DokuCleaner


def make_messy_df():
    """Return a 10-row DataFrame with exactly one problem of each kind.

    - 1 blank:   the last row has no age
    - 1 repeat:  row 8 is a copy of row 2 (29, "c")
    - 1 outlier: 400 in the age column
    """
    return pd.DataFrame({
        "age": [25, 27, 29, 31, 33, 35, 37, 400, 29, None],
        "name": ["a", "b", "c", "d", "e", "f", "g", "h", "c", "j"],
    })


def make_clean_df():
    """Return a DataFrame with no blanks, no repeats, and no outliers."""
    return pd.DataFrame({
        "age": [10, 11, 12, 13, 14, 15],
        "name": ["a", "b", "c", "d", "e", "f"],
    })


class TestDokuCleanerInit(unittest.TestCase):
    """Tests for creating a DokuCleaner."""

    def test_non_dataframe_raises_type_error(self):
        with self.assertRaises(TypeError):
            DokuCleaner([1, 2, 3])

    def test_invalid_missing_strategy_raises_value_error(self):
        with self.assertRaises(ValueError):
            DokuCleaner(make_messy_df(), missing_strategy="bad")

    def test_invalid_duplicate_keep_raises_value_error(self):
        with self.assertRaises(ValueError):
            DokuCleaner(make_messy_df(), duplicate_keep="middle")

    def test_invalid_outlier_method_raises_value_error(self):
        with self.assertRaises(ValueError):
            DokuCleaner(make_messy_df(), outlier_method="bad")

    def test_invalid_outlier_action_raises_value_error(self):
        with self.assertRaises(ValueError):
            DokuCleaner(make_messy_df(), outlier_action="bad")


class TestDokuCleanerRunAll(unittest.TestCase):
    """Tests for run_all() on a messy DataFrame."""

    def setUp(self):
        self.df = make_messy_df()
        self.cleaner = DokuCleaner(self.df, missing_strategy="median")
        self.result = self.cleaner.run_all()

    def test_returns_a_dataframe(self):
        self.assertIsInstance(self.result, pd.DataFrame)

    def test_no_blanks_left(self):
        self.assertEqual(int(self.result.isna().sum().sum()), 0)

    def test_blank_is_filled_with_the_median(self):
        self.assertIn("j", self.result["name"].tolist())
        filled = self.result.loc[self.result["name"] == "j", "age"].iloc[0]
        self.assertEqual(filled, 31)

    def test_no_repeated_rows_left(self):
        self.assertEqual(int(self.result.duplicated().sum()), 0)

    def test_repeated_row_is_removed(self):
        self.assertEqual(len(self.result), 9)

    def test_outlier_is_capped(self):
        self.assertAlmostEqual(self.result["age"].max(), 44.0)

    def test_original_dataframe_is_not_changed(self):
        self.assertEqual(len(self.df), 10)
        self.assertEqual(int(self.df["age"].isna().sum()), 1)
        self.assertEqual(self.df["age"].max(), 400)


class TestDokuCleanerReport(unittest.TestCase):
    """Tests for get_report() and the PuzzleReport it returns."""

    def setUp(self):
        self.cleaner = DokuCleaner(make_messy_df(), missing_strategy="median")
        self.cleaner.run_all()
        self.report = self.cleaner.get_report()

    def test_get_report_before_run_all_raises_runtime_error(self):
        fresh = DokuCleaner(make_messy_df())
        with self.assertRaises(RuntimeError):
            fresh.get_report()

    def test_get_report_returns_a_puzzle_report(self):
        self.assertIsInstance(self.report, PuzzleReport)

    def test_report_counts_each_kind_of_fix(self):
        summary = self.report.summary()
        self.assertEqual(summary["blanks_filled"], 1)
        self.assertEqual(summary["repeats_removed"], 1)
        self.assertEqual(summary["anomaly_fixed"], 1)

    def test_report_total_changes(self):
        self.assertEqual(self.report.total_changes, 3)

    def test_report_problems_found_and_left(self):
        summary = self.report.summary()
        self.assertEqual(summary["problems_found"], 3)
        self.assertEqual(summary["problems_left"], 0)

    def test_report_status_is_solved(self):
        self.assertEqual(self.report.summary()["status"], "Solved")

    def test_report_str(self):
        self.assertEqual(
            str(self.report),
            "Filled 1 blanks | Removed 1 repeats | Fixed 1 anomaly",
        )

    def test_two_runs_on_the_same_data_give_equal_reports(self):
        other = DokuCleaner(make_messy_df(), missing_strategy="median")
        other.run_all()
        self.assertEqual(self.report, other.get_report())


class TestDokuCleanerOptions(unittest.TestCase):
    """Tests that the options passed to DokuCleaner reach the cleaners."""

    def test_drop_strategy_removes_the_blank_row(self):
        cleaner = DokuCleaner(make_messy_df(), missing_strategy="drop")
        result = cleaner.run_all()
        self.assertNotIn("j", result["name"].tolist())
        self.assertEqual(len(result), 8)

    def test_remove_action_drops_the_outlier_row(self):
        cleaner = DokuCleaner(
            make_messy_df(), missing_strategy="median", outlier_action="remove"
        )
        result = cleaner.run_all()
        self.assertNotIn(400, result["age"].tolist())
        self.assertEqual(len(result), 8)

    def test_duplicate_subset_changes_what_counts_as_a_repeat(self):
        df = pd.DataFrame({"id": [1, 1, 2], "value": [10, 20, 30]})
        result = DokuCleaner(df, duplicate_subset=["id"]).run_all()
        self.assertEqual(len(result), 2)


class TestDokuCleanerCleanData(unittest.TestCase):
    """Tests for data that has no problems."""

    def test_clean_data_is_unchanged(self):
        df = make_clean_df()
        result = DokuCleaner(df).run_all()
        self.assertTrue(result.equals(df))

    def test_clean_data_report_has_no_changes(self):
        cleaner = DokuCleaner(make_clean_df())
        cleaner.run_all()
        report = cleaner.get_report()
        self.assertEqual(report.total_changes, 0)
        self.assertEqual(report.summary()["status"], "Solved")


if __name__ == "__main__":
    unittest.main()
