from __future__ import annotations

import pandas as pd
from .base import SudoCleaner


class GridBlanks(SudoCleaner):
    """Handles missing values (empty cells) in a pandas DataFrame."""

    VALID_STRATEGIES = ("mean", "median", "mode", "drop")

    def __init__(self, data: pd.DataFrame, strategy: str = "median",
                 exclude_columns: list | None = None):
        super().__init__(data)
        self._exclude = self._check_columns(exclude_columns)
        self._strategy: str = "median"
        self.strategy = strategy

    @property
    def strategy(self) -> str:
        """Return the current missing-value handling strategy."""
        return self._strategy

    @strategy.setter
    def strategy(self, value: str) -> None:
        """Validate and set the fill/drop strategy."""
        if not isinstance(value, str) or value.lower() not in self.VALID_STRATEGIES:
            raise ValueError(
                f"Invalid strategy '{value}'. Must be one of {self.VALID_STRATEGIES}."
            )
        self._strategy = value.lower()

    def detect(self) -> dict:
        """Return the number of blank (NaN/null) cells per column."""
        return self._data.drop(columns=list(self._exclude)).isna().sum().to_dict()

    def clean(self) -> pd.DataFrame:
        """Fill or drop blank cells based on _strategy, save to _data, and return it."""
        df = self._data.copy()

        if self._strategy == "drop":
            df = df.dropna(subset=[c for c in df.columns if c not in self._exclude])
        elif self._strategy == "mean":
            for col in df.select_dtypes(include="number").columns.difference(self._exclude):
                if df[col].isna().any():
                    df[col] = df[col].fillna(df[col].mean())
        elif self._strategy == "median":
            for col in df.select_dtypes(include="number").columns.difference(self._exclude):
                if df[col].isna().any():
                    df[col] = df[col].fillna(df[col].median())
        elif self._strategy == "mode":
            for col in df.columns.difference(self._exclude):
                if df[col].isna().any():
                    modes = df[col].mode(dropna=True)
                    if not modes.empty:
                        df[col] = df[col].fillna(modes.iloc[0])

        self._data = df
        return self.data
