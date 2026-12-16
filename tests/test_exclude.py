import numpy as np
import pandas as pd
import pytest

import sudokleanse
from sudokleanse import DokuCleaner

DATA = pd.DataFrame({"id": [1, 2, 3, 4, 900], "x": [10, np.nan, 11, 12, 13]})


def test_excluded_column_is_untouched():
    out = DokuCleaner(DATA, exclude_columns=["id"]).run_all()
    assert out["id"].tolist() == [1, 2, 3, 4, 900]
    assert out["x"].isna().sum() == 0


@pytest.mark.parametrize("bad, error", [("id", TypeError), (["nope"], ValueError)])
def test_bad_exclude_columns(bad, error):
    with pytest.raises(error):
        DokuCleaner(DATA, exclude_columns=bad)


def test_public_api():
    assert sudokleanse.__version__ == "0.1.2"
    assert callable(sudokleanse.load_data)


def test_sample_data_loads():
    assert sudokleanse.load_sample_data().shape == (230, 21)
