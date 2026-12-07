"""Unit tests for sudokleanse/gridrepeats.py."""

import pandas as pd
import pytest

from sudokleanse.base import SudoCleaner
from sudokleanse.gridrepeats import GridRepeats


@pytest.fixture
def df():
    # row 1 repeats row 0 on every column; row 3 repeats them on column "a" only
    return pd.DataFrame({"a": [1, 1, 2, 1], "b": [3, 3, 4, 5]})


# ---------- construction and inheritance ----------

def test_is_child_of_sudocleaner(df):
    assert isinstance(GridRepeats(df), SudoCleaner)


def test_defaults(df):
    handler = GridRepeats(df)
    assert handler.keep == "first"
    assert handler._subset is None


def test_non_dataframe_raises_type_error():
    with pytest.raises(TypeError):
        GridRepeats([[1, 2], [1, 2]])


def test_subset_string_raises_type_error(df):
    with pytest.raises(TypeError):
        GridRepeats(df, subset="a")


def test_original_dataframe_not_modified(df):
    before = df.copy()
    GridRepeats(df).clean()
    pd.testing.assert_frame_equal(df, before)


# ---------- keep property ----------

@pytest.mark.parametrize("value", ["first", "last"])
def test_keep_accepts_valid_values(df, value):
    handler = GridRepeats(df, keep=value)
    assert handler.keep == value


@pytest.mark.parametrize("value", [False, True, None, "all", "", 1])
def test_keep_rejects_invalid_values_in_constructor(df, value):
    with pytest.raises(ValueError):
        GridRepeats(df, keep=value)


def test_keep_setter_changes_value(df):
    handler = GridRepeats(df)
    handler.keep = "last"
    assert handler.keep == "last"


def test_keep_setter_rejects_invalid_value_and_keeps_old(df):
    handler = GridRepeats(df)
    with pytest.raises(ValueError):
        handler.keep = "middle"
    assert handler.keep == "first"


# ---------- detect() ----------

def test_detect_returns_dataframe(df):
    assert isinstance(GridRepeats(df).detect(), pd.DataFrame)


def test_detect_finds_repeated_rows_keep_first(df):
    found = GridRepeats(df).detect()
    assert list(found.index) == [1]


def test_detect_keep_last_flags_the_earlier_copy(df):
    found = GridRepeats(df, keep="last").detect()
    assert list(found.index) == [0]


def test_detect_with_subset(df):
    found = GridRepeats(df, subset=["a"]).detect()
    assert list(found.index) == [1, 3]


def test_detect_does_not_change_data(df):
    handler = GridRepeats(df)
    handler.detect()
    assert len(handler) == 4
    pd.testing.assert_frame_equal(handler.data, df)


def test_detect_returns_empty_when_no_repeats():
    clean = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    assert GridRepeats(clean).detect().empty


def test_detect_count_matches_rows_removed(df):
    handler = GridRepeats(df, subset=["a"])
    found = len(handler.detect())
    before = len(handler)
    handler.clean()
    assert before - len(handler) == found


# ---------- clean() ----------

def test_clean_returns_dataframe_without_repeats(df):
    result = GridRepeats(df).clean()
    assert isinstance(result, pd.DataFrame)
    assert not result.duplicated().any()
    assert list(result.index) == [0, 2, 3]


def test_clean_keep_last(df):
    result = GridRepeats(df, keep="last").clean()
    assert list(result.index) == [1, 2, 3]


def test_clean_with_subset(df):
    result = GridRepeats(df, subset=["a"]).clean()
    assert list(result.index) == [0, 2]


def test_clean_saves_result_in_data(df):
    handler = GridRepeats(df)
    result = handler.clean()
    pd.testing.assert_frame_equal(handler.data, result)
    assert len(handler) == 3


def test_clean_then_detect_finds_nothing(df):
    handler = GridRepeats(df)
    handler.clean()
    assert handler.detect().empty


def test_clean_is_idempotent(df):
    handler = GridRepeats(df)
    first = handler.clean()
    second = handler.clean()
    pd.testing.assert_frame_equal(first, second)


def test_clean_returns_copy_not_internal_data(df):
    handler = GridRepeats(df)
    result = handler.clean()
    result.iloc[0, 0] = 999
    assert handler.data.iloc[0, 0] != 999


def test_clean_leaves_data_unchanged_when_no_repeats():
    clean = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    result = GridRepeats(clean).clean()
    pd.testing.assert_frame_equal(result, clean)


def test_empty_dataframe():
    empty = pd.DataFrame({"a": [], "b": []})
    handler = GridRepeats(empty)
    assert handler.detect().empty
    assert handler.clean().empty
    assert len(handler) == 0


def test_all_rows_identical_leaves_one():
    same = pd.DataFrame({"a": [7, 7, 7], "b": ["x", "x", "x"]})
    assert len(GridRepeats(same).clean()) == 1


def test_missing_values_count_as_equal():
    with_nan = pd.DataFrame({"a": [1, 1, 2], "b": [None, None, 3]})
    assert list(GridRepeats(with_nan).detect().index) == [1]


# ---------- inherited behaviour ----------

def test_len_counts_rows(df):
    assert len(GridRepeats(df)) == 4


def test_set_data_replaces_data(df):
    handler = GridRepeats(df)
    new = pd.DataFrame({"a": [1, 1], "b": [2, 2]})
    handler.set_data(new)
    assert len(handler) == 2
    assert len(handler.clean()) == 1
