"""the pipeline that runs every Sudokleanse cleaner in order."""

from __future__ import annotations

from typing import Any
import pandas as pd

from .gridblanks import GridBlanks
from .gridrepeats import GridRepeats
from .gridanomaly import GridAnomaly
from .puzzlereport import PuzzleReport


class DokuCleaner:
    """Pipeline class that orchestrates GridBlanks, GridRepeats, and GridAnomaly."""

    def __init__(
        self,
        data: pd.DataFrame,
        missing_strategy: str = "median",
        duplicate_subset: list[str] | None = None,
        duplicate_keep: str = "first",
        outlier_method: str = "iqr",
        outlier_threshold: float | None = None,
        outlier_action: str = "cap",
        exclude_columns: list[str] | None = None,
    ) -> None:
        """Set up the three cleaners.

        Args:
            data: The dataset to clean. It is never modified.
            missing_strategy: "median", "mean", "mode" or "drop".
            duplicate_subset: Columns compared for repeats. None means all.
            duplicate_keep: "first" or "last".
            outlier_method: "iqr" or "zscore".
            outlier_threshold: Cutoff above 0. None uses the method default.
            outlier_action: "cap" or "remove".
            exclude_columns: Columns that are never filled or treated as
                outliers, such as ID columns.

        Raises:
            TypeError: If data is not a DataFrame.
            ValueError: If a setting or column name is invalid.
        """
        if not isinstance(data, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame.")

        initial_df = data.copy()
        self._original = initial_df
        self._missing_handler = GridBlanks(
            initial_df, strategy=missing_strategy, exclude_columns=exclude_columns
        )
        self._duplicate_handler = GridRepeats(
            initial_df, subset=duplicate_subset, keep=duplicate_keep
        )
        self._outlier_handler = GridAnomaly(
            initial_df,
            method=outlier_method,
            threshold=outlier_threshold,
            action=outlier_action,
            exclude_columns=exclude_columns,
        )
        self._report: PuzzleReport | None = None

    @staticmethod
    def _count_blanks(detected: dict[str, int]) -> int:
        return sum(int(count) for count in detected.values())

    @staticmethod
    def _count_repeats(detected: pd.DataFrame) -> int:
        return len(detected)

    @staticmethod
    def _count_anomalies(detected: dict[str, Any]) -> int:
        total = 0
        for values in detected.values():
            if isinstance(values, (int, float)):
                total += int(values)
            else:
                total += len(values)
        return total

    def _count_all_problems(self, df: pd.DataFrame) -> tuple[int, int, int]:
        """Sync all handlers to `df` and return (blanks, repeats, anomalies)."""
        self._missing_handler.set_data(df)
        self._duplicate_handler.set_data(df)
        self._outlier_handler.set_data(df)

        blanks = self._count_blanks(self._missing_handler.detect())
        repeats = self._count_repeats(self._duplicate_handler.detect())
        anomalies = self._count_anomalies(self._outlier_handler.detect())
        return blanks, repeats, anomalies

    def run_all(self) -> pd.DataFrame:
        """Detect initial problems, run all cleaners in order, and build the report.

        Always starts from the original data, so calling it again gives
        the same result and the same report.

        Returns:
            pd.DataFrame: The cleaned data (a new DataFrame).
        """
        # count all problems before cleaning
        init_blanks, init_repeats, init_anomalies = self._count_all_problems(self._original)
        problems_found = init_blanks + init_repeats + init_anomalies

        # Missing values
        blanks_before = self._count_blanks(self._missing_handler.detect())
        df_after_blanks = self._missing_handler.clean()
        blanks_after = self._count_blanks(self._missing_handler.detect())
        blanks_filled = max(0, blanks_before - blanks_after)

        # Duplicate rows
        self._duplicate_handler.set_data(df_after_blanks)
        repeats_before = self._count_repeats(self._duplicate_handler.detect())
        df_after_repeats = self._duplicate_handler.clean()
        repeats_after = self._count_repeats(self._duplicate_handler.detect())
        repeats_removed = max(0, repeats_before - repeats_after)

        # Outliers / anomalies
        self._outlier_handler.set_data(df_after_repeats)
        anomalies_before = self._count_anomalies(self._outlier_handler.detect())
        cleaned_df = self._outlier_handler.clean()
        anomalies_after = self._count_anomalies(self._outlier_handler.detect())
        misfits_fixed = max(0, anomalies_before - anomalies_after)

        # count remaining problems across the final cleaned DataFrame
        left_blanks, left_repeats, left_anomalies = self._count_all_problems(cleaned_df)
        problems_left = left_blanks + left_repeats + left_anomalies

        # populate the report
        self._report = PuzzleReport(
            blanks_filled=blanks_filled,
            repeats_removed=repeats_removed,
            anomaly_fixed=misfits_fixed,
            problems_found=problems_found,
            problems_left=problems_left,
        )

        return cleaned_df

    def get_report(self) -> PuzzleReport:
        """Return the PuzzleReport generated by run_all()."""
        if self._report is None:
            raise RuntimeError("No report available yet. Call run_all() first.")
        return self._report
