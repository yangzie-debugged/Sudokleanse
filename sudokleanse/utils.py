"""Helper functions: loading data files and reading 9x9 Sudoku-style grids."""

from __future__ import annotations

from importlib.resources import files
from pathlib import Path
from typing import List, Any

import pandas as pd
import numpy as np


def load_data(path, **kwargs) -> pd.DataFrame:
    """Load a data file into a DataFrame, choosing the reader from the extension.

    Supported files: .csv, .tsv, .xlsx, .xls, .json, .parquet.

    Args:
        path: Path to the file.
        **kwargs: Extra options passed to the pandas reader
            (for example sep=";" or nrows=1000).

    Returns:
        pd.DataFrame: The loaded data.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file type is not supported.
    """
    file = Path(path)
    if not file.is_file():
        raise FileNotFoundError(f"No such file: {file}")

    suffix = file.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(file, **kwargs)
    if suffix == ".tsv":
        return pd.read_csv(file, sep="\t", **kwargs)
    if suffix in (".xlsx", ".xls"):
        return pd.read_excel(file, **kwargs)
    if suffix == ".json":
        return pd.read_json(file, **kwargs)
    if suffix == ".parquet":
        return pd.read_parquet(file, **kwargs)
    raise ValueError(
        f"Unsupported file type '{suffix}'. Use .csv, .tsv, .xlsx, .xls, .json or .parquet."
    )


def get_rows(grid: Any) -> List[List]:
    """Return the grid (DataFrame, NumPy array, or nested list) as a list of rows."""
    if isinstance(grid, pd.DataFrame):
        return grid.values.tolist()
    if isinstance(grid, np.ndarray):
        return grid.tolist()
    return [list(row) for row in grid]


def get_columns(grid: Any) -> List[List]:
    """Return the grid as a list of columns (works for any rectangular grid)."""
    rows = get_rows(grid)
    if not rows:
        return []
    return [list(column) for column in zip(*rows)]


def get_subgrids(grid: Any) -> List[List]:
    """Return the nine 3x3 boxes of a 9x9 grid, each as a flat list of 9 values.

    Raises:
        ValueError: If the grid is not 9x9.
    """
    rows = get_rows(grid)
    if len(rows) != 9 or any(len(row) != 9 for row in rows):
        raise ValueError("get_subgrids needs a 9x9 grid")
    boxes = []
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            box = []
            for r in range(br, br + 3):
                for c in range(bc, bc + 3):
                    box.append(rows[r][c])
            boxes.append(box)
    return boxes


def normalize_grid(grid: Any, fill_blanks: bool = False) -> np.ndarray:
    """Return the grid as a float NumPy array.

    Args:
        grid: A DataFrame, NumPy array, or nested list.
        fill_blanks: If True, None and "" cells become 0 first.

    Returns:
        np.ndarray: The grid converted to floats.
    """
    rows = get_rows(grid)
    arr = np.array(rows, dtype=object)
    if fill_blanks:
        mask = (arr == None) | (arr == "")  # noqa: E711
        arr = np.where(mask, 0, arr)
    return arr.astype(float)


def load_sample_data(name: str | None = None, **kwargs) -> pd.DataFrame:
    """Load a bundled dataset from ``sudokleanse/sample_data``.

    Args:
        name: Optional filename (with or without extension) inside
            ``sudokleanse/sample_data``. If omitted, loads the first
            supported sample file found.
        **kwargs: Extra options forwarded to ``load_data``.

    Returns:
        pd.DataFrame: The loaded sample DataFrame.

    Raises:
        FileNotFoundError: If ``sample_data`` is missing or the requested
            sample file cannot be found.
    """
    sample_dir = files("sudokleanse").joinpath("sample_data")
    supported_exts = {".csv", ".tsv", ".xlsx", ".xls", ".json", ".parquet"}

    available = sorted(
        (
            entry
            for entry in sample_dir.iterdir()
            if entry.is_file() and entry.suffix.lower() in supported_exts
        ),
        key=lambda entry: entry.name.lower(),
    )

    if not available:
        raise FileNotFoundError(
            "No supported sample data files found in 'sudokleanse/sample_data'."
        )

    if name is None:
        return load_data(Path(str(available[0])), **kwargs)

    requested = Path(name)
    for entry in available:
        if entry.name == requested.name or entry.stem == name:
            return load_data(Path(str(entry)), **kwargs)

    available_names = ", ".join(entry.name for entry in available)
    raise FileNotFoundError(
        f"Sample dataset '{name}' not found. Available files: {available_names}"
    )
