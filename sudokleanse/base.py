"""abstract parent class for all Sudokleanse cleaners"""

from abc import ABC, abstractmethod
import pandas as pd


class SudoCleaner(ABC):
    """Parent class of all Sudokleanse cleaners.

    It stores the dataset and gives every child class
    (gridblanks, gridrepeats, gridanomaly) the same data handling,
    validation, and display methods.

    Attributes:
        _data (pd.DataFrame): Protected copy of the dataset.
    """

    def __init__(self, data):
        """Create a cleaner with a validated copy of the data.

        Args:
            data (pd.DataFrame): The dataset to clean.

        Raises:
            TypeError: If data is not a pandas DataFrame.
        """
        self._data = self._validate(data)

    # Validation (helper)
    @staticmethod
    def _validate(data):
        """Check that data is a DataFrame and return a copy of it."""
        if not isinstance(data, pd.DataFrame):
            raise TypeError("data must be a pandas DataFrame")
        return data.copy()

    def _check_columns(self, columns):
        """Validate a list of column names to skip and return it as a tuple."""
        if columns is None:
            return ()
        if isinstance(columns, str):
            raise TypeError("exclude_columns must be a list of column names, not a string")
        columns = tuple(columns)
        missing = [col for col in columns if col not in self._data.columns]
        if missing:
            raise ValueError(f"Unknown column(s) in exclude_columns: {missing}")
        return columns

    # Encapsulation: accessor and setter
    @property
    def data(self):
        """pd.DataFrame: A copy of the current data.

        It is a copy, so changing the returned DataFrame never changes
        the data stored inside the cleaner.
        """
        return self._data.copy()

    def set_data(self, data):
        """Replace the stored data with a validated copy.

        Args:
            data (pd.DataFrame): The new dataset.

        Raises:
            TypeError: If data is not a pandas DataFrame.
        """
        self._data = self._validate(data)

    # Abstract methods (child classes must override)
    @abstractmethod
    def detect(self):
        """Find the problems in the data. Overridden by child classes."""

    @abstractmethod
    def clean(self):
        """Fix the problems in the data and save the result in _data.

        Overridden by child classes.
        """

    # dunder methods
    def __repr__(self):
        """Return a technical string, e.g. GridBlanks(rows=100, cols=5)."""
        rows, cols = self._data.shape
        return f"{type(self).__name__}(rows={rows}, cols={cols})"

    def __len__(self):
        """Return the number of rows in the data."""
        return len(self._data)
