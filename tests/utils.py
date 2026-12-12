from typing import List, Any
import pandas as pd
import numpy as np


def get_rows(grid: Any) -> List[List]:
    if isinstance(grid, pd.DataFrame):
        return grid.values.tolist()
    if isinstance(grid, np.ndarray):
        return grid.tolist()
    return [list(row) for row in grid]


def get_columns(grid: Any) -> List[List]:
    rows = get_rows(grid)
    if not rows:
        return []
    return [[rows[r][c] for r in range(9)] for c in range(9)]


def get_subgrids(grid: Any) -> List[List]:
    rows = get_rows(grid)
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
    rows = get_rows(grid)
    arr = np.array(rows, dtype=object)
    if fill_blanks:
        mask = (arr == None) | (arr == "")  # noqa: E711
        arr = np.where(mask, 0, arr)
    return arr.astype(float)
  
