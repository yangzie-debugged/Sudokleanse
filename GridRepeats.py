"""Duplicate row detection and removal for Sudokleanse."""

import pandas as pd

from .base import SudoCleaner


class GridRepeats(SudoCleaner):
    """Finds and removes repeated rows.

    Parameters
    ----------
    data : pandas.DataFrame
        The dataset to clean.
    subset : list, optional
        Columns to compare. None means all columns.
    keep : str, optional
        Which copy to keep: "first" (default) or "last".
    """

    def __init__(self, data, subset=None, keep="first"):
        super().__init__(data)
        if isinstance(subset, str):
            raise TypeError("subset must be a list of column names, not a string")
        self._subset = None if subset is None else list(subset)
        self.keep = keep  # goes through the setter, so it is validated

    @property
    def keep(self):
        """Which copy of a repeated row is kept."""
        return self._keep

    @keep.setter
    def keep(self, value):
        if value not in ("first", "last"):
            raise ValueError('keep must be "first" or "last"')
        self._keep = value

    def detect(self) -> pd.DataFrame:
        """Return the repeated rows that clean() would remove."""
        repeated = self._data.duplicated(subset=self._subset, keep=self._keep)
        return self._data[repeated].copy()

    def clean(self) -> pd.DataFrame:
        """Remove repeated rows, save the result in _data, and return it."""
        self._data = self._data.drop_duplicates(subset=self._subset, keep=self._keep)
        return self._data.copy()
