"""finds and fixes numbers that don't belong (outliers)."""
import pandas as pd

from .base import SudoCleaner




class GridAnomaly(SudoCleaner):
    """Detect and fix outliers in the numeric columns of a DataFrame.

    Attributes:
        _method (str): Detection method, "iqr" or "zscore".
        _threshold (float): Cutoff. None means use the default
            (1.5 for IQR, 3 for Z-score).
        _action (str): What to do with outliers, "cap" or "remove".
    """

    _METHODS = ("iqr", "zscore")
    _ACTIONS = ("cap", "remove")
    _DEFAULT_THRESHOLDS = {"iqr": 1.5, "zscore": 3}

    def __init__(self, data, method="iqr", threshold=None, action="cap",
                 exclude_columns=None):
        """Create a GridAnomaly cleaner.

        Args:
            data (pd.DataFrame): The dataset to clean.
            method (str): "iqr" or "zscore".
            threshold (float): Cutoff greater than 0. None uses the default.
            action (str): "cap" or "remove".
            exclude_columns (list): Columns to leave alone, such as IDs.

        Raises:
            TypeError: If data is not a DataFrame.
            ValueError: If method, threshold, or action is invalid.
        """
        super().__init__(data)
        self._exclude = self._check_columns(exclude_columns)
        self.method = method
        self.threshold = threshold
        self.action = action

    # encapsulation: properties and setters 
    @property
    def method(self):
        """str: The detection method ("iqr" or "zscore")."""
        return self._method

    @method.setter
    def method(self, value):
        if value not in self._METHODS:
            raise ValueError("method must be 'iqr' or 'zscore'")
        self._method = value

    @property
    def threshold(self):
        """float: The cutoff used to decide what is an outlier."""
        if self._threshold is None:
            return self._DEFAULT_THRESHOLDS[self._method]
        return self._threshold

    @threshold.setter
    def threshold(self, value):
        if value is not None and (not isinstance(value, (int, float)) or value <= 0):
            raise ValueError("threshold must be a number greater than 0")
        self._threshold = value

    @property
    def action(self):
        """str: What to do with outliers ("cap" or "remove")."""
        return self._action

    @action.setter
    def action(self, value):
        if value not in self._ACTIONS:
            raise ValueError("action must be 'cap' or 'remove'")
        self._action = value

    # ze helper
    def _bounds(self):
        """Return {column: (lower, upper)} for every numeric column."""
        bounds = {}
        numbers = self._data.select_dtypes(include="number")
        for col in numbers.columns.difference(self._exclude, sort=False):
            values = numbers[col]
            if self._method == "iqr":
                q1, q3 = values.quantile(0.25), values.quantile(0.75)
                spread = (q3 - q1) * self.threshold
                bounds[col] = (q1 - spread, q3 + spread)
            else:
                mean = values.mean()
                spread = values.std() * self.threshold
                bounds[col] = (mean - spread, mean + spread)
        return bounds

    # overridden methods (polymorphism)
    def detect(self):
        """Return the outlier values found in each numeric column."""
        found = {}
        for col, (lower, upper) in self._bounds().items():
            values = self._data[col]
            found[col] = values[(values < lower) | (values > upper)].tolist()
        return found

    def clean(self):
        """Cap or remove the outliers, save the result in _data, and return a copy."""
        bounds = self._bounds()
        cleaned = self._data.copy()

        if self._action == "cap":
            for col, (lower, upper) in bounds.items():
                cleaned[col] = cleaned[col].clip(lower, upper)
        else:
            is_outlier = pd.Series(False, index=cleaned.index)
            for col, (lower, upper) in bounds.items():
                is_outlier |= (cleaned[col] < lower) | (cleaned[col] > upper)
            cleaned = cleaned[~is_outlier]

        self._data = cleaned
        return self._data.copy()
