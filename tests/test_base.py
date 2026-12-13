"""Unit tests for sudokleanse/base.py (SudoCleaner)."""

import pandas as pd
import pytest

from sudokleanse.base import SudoCleaner


class DummyCleaner(SudoCleaner):
    """Smallest possible child class, so the abstract parent can be tested."""

    def detect(self):
        return {}

    def clean(self):
        return self._data


@pytest.fixture
def df():
    return pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})


# ---------- abstraction ----------

def test_cannot_create_sudocleaner_directly(df):
    with pytest.raises(TypeError):
        SudoCleaner(df)


def test_child_without_detect_and_clean_cannot_be_created(df):
    class Incomplete(SudoCleaner):
        pass

    with pytest.raises(TypeError):
        Incomplete(df)


def test_child_with_only_detect_cannot_be_created(df):
    class OnlyDetect(SudoCleaner):
        def detect(self):
            return {}

    with pytest.raises(TypeError):
        OnlyDetect(df)


def test_child_with_only_clean_cannot_be_created(df):
    class OnlyClean(SudoCleaner):
        def clean(self):
            return self._data

    with pytest.raises(TypeError):
        OnlyClean(df)


def test_child_with_detect_and_clean_can_be_created(df):
    assert isinstance(DummyCleaner(df), SudoCleaner)


def test_detect_and_clean_are_abstract():
    assert SudoCleaner.__abstractmethods__ == frozenset({"detect", "clean"})


# ---------- construction and validation ----------

def test_init_stores_the_data(df):
    cleaner = DummyCleaner(df)
    pd.testing.assert_frame_equal(cleaner.data, df)


@pytest.mark.parametrize("bad", [None, [1, 2, 3], {"a": [1]}, "text", 42, pd.Series([1, 2])])
def test_init_rejects_non_dataframe(bad):
    with pytest.raises(TypeError):
        DummyCleaner(bad)


def test_init_stores_a_copy_not_the_original(df):
    cleaner = DummyCleaner(df)
    df.loc[0, "a"] = 999
    assert cleaner.data.loc[0, "a"] == 1


def test_changing_the_original_columns_does_not_affect_cleaner(df):
    cleaner = DummyCleaner(df)
    df["new"] = 0
    assert "new" not in cleaner.data.columns


def test_validate_returns_a_copy(df):
    result = SudoCleaner._validate(df)
    assert result is not df
    pd.testing.assert_frame_equal(result, df)


def test_validate_rejects_non_dataframe():
    with pytest.raises(TypeError):
        SudoCleaner._validate([1, 2, 3])


def test_empty_dataframe_is_accepted():
    cleaner = DummyCleaner(pd.DataFrame())
    assert len(cleaner) == 0


# ---------- data property (encapsulation) ----------

def test_data_returns_a_dataframe(df):
    assert isinstance(DummyCleaner(df).data, pd.DataFrame)


def test_data_property_is_read_only(df):
    cleaner = DummyCleaner(df)
    with pytest.raises(AttributeError):
        cleaner.data = pd.DataFrame({"x": [1]})


def test_data_is_a_property():
    assert isinstance(SudoCleaner.data, property)
    assert SudoCleaner.data.fset is None


# ---------- set_data() ----------

def test_set_data_replaces_the_data(df):
    cleaner = DummyCleaner(df)
    new = pd.DataFrame({"x": [10, 20]})
    cleaner.set_data(new)
    pd.testing.assert_frame_equal(cleaner.data, new)
    assert len(cleaner) == 2


def test_set_data_stores_a_copy(df):
    cleaner = DummyCleaner(df)
    new = pd.DataFrame({"x": [10, 20]})
    cleaner.set_data(new)
    new.loc[0, "x"] = -1
    assert cleaner.data.loc[0, "x"] == 10


@pytest.mark.parametrize("bad", [None, [1, 2], "text", 5])
def test_set_data_rejects_non_dataframe(df, bad):
    cleaner = DummyCleaner(df)
    with pytest.raises(TypeError):
        cleaner.set_data(bad)


def test_set_data_keeps_old_data_when_rejected(df):
    cleaner = DummyCleaner(df)
    with pytest.raises(TypeError):
        cleaner.set_data("not a dataframe")
    pd.testing.assert_frame_equal(cleaner.data, df)


# ---------- dunder methods ----------

def test_len_returns_number_of_rows(df):
    assert len(DummyCleaner(df)) == 3


def test_len_updates_after_set_data(df):
    cleaner = DummyCleaner(df)
    cleaner.set_data(pd.DataFrame({"x": range(10)}))
    assert len(cleaner) == 10


def test_repr_shows_class_name_rows_and_columns(df):
    assert repr(DummyCleaner(df)) == "DummyCleaner(rows=3, cols=2)"


def test_repr_uses_the_child_class_name(df):
    class Other(DummyCleaner):
        pass

    assert repr(Other(df)).startswith("Other(")


def test_repr_updates_after_set_data(df):
    cleaner = DummyCleaner(df)
    cleaner.set_data(pd.DataFrame({"x": [1, 2, 3, 4], "y": [1, 2, 3, 4], "z": [1, 2, 3, 4]}))
    assert repr(cleaner) == "DummyCleaner(rows=4, cols=3)"


# ---------- child methods are called through the parent type (polymorphism) ----------

def test_child_methods_work_through_parent_reference(df):
    cleaner: SudoCleaner = DummyCleaner(df)
    assert cleaner.detect() == {}
    pd.testing.assert_frame_equal(cleaner.clean(), df)
