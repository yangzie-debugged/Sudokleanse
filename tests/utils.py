import numpy as np
import pandas as pd
from sudokleanse.utils import get_rows, get_columns, get_subgrids, normalize_grid


VALID_GRID = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

DF_GRID = pd.DataFrame(VALID_GRID)
NP_GRID = np.array(VALID_GRID)


def test_get_rows_list():
    rows = get_rows(VALID_GRID)
    assert len(rows) == 9
    assert rows[0][0] == 5


def test_get_rows_dataframe():
    rows = get_rows(DF_GRID)
    assert len(rows) == 9


def test_get_rows_numpy():
    rows = get_rows(NP_GRID)
    assert len(rows) == 9


def test_get_columns_basic():
    cols = get_columns(VALID_GRID)
    assert len(cols) == 9
    assert cols[0][0] == 5
    assert cols[1][0] == 3


def test_get_columns_dataframe():
    cols = get_columns(DF_GRID)
    assert len(cols) == 9


def test_get_subgrids_count():
    boxes = get_subgrids(VALID_GRID)
    assert len(boxes) == 9


def test_get_subgrids_first_box():
    boxes = get_subgrids(VALID_GRID)
    assert len(boxes[0]) == 9


def test_normalize_grid_returns_array():
    result = normalize_grid(VALID_GRID)
    assert isinstance(result, np.ndarray)
    assert result.shape == (9, 9)


def test_normalize_grid_from_dataframe():
    result = normalize_grid(DF_GRID)
    assert result.shape == (9, 9)
  
