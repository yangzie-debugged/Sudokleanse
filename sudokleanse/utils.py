from importlib.resources import files
from pathlib import Path
import pandas as pd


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
