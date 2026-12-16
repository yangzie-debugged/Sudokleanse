<h1 align="center">Sudokleanse</h1>

<p align="center"><em>Fill the blanks. Remove the repeats. Fix the anomalies.</em></p>

<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.9%2B-blue" alt="Python 3.9+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License"></a>
  <a href="https://github.com/yangzie-debugged/Sudokleanse/actions/workflows/tests.yml"><img src="https://github.com/yangzie-debugged/Sudokleanse/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
</p>

<p align="center">
  <a href="#installation">Install</a> &nbsp;·&nbsp;
  <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
  <a href="#options">Options</a> &nbsp;·&nbsp;
  <a href="#how-the-report-works">Report</a> &nbsp;·&nbsp;
  <a href="#object-oriented-design">OOP design</a> &nbsp;·&nbsp;
  <a href="#demo">Demo</a>
</p>

---

**Data-cleaning library that solves messy pandas.df like a puzzle.**
Sudokleanse fills the blanks, removes the repeats, and fixes the numbers that don't belong, then hands back a puzzle report that says how much it changed and whether the puzzle is **Solved**.

## Why Sudokleanse?

Raw data is rarely ready for analysis. It has empty cells, rows that appear twice, and values that are clearly wrong, and cleaning them usually means writing the same pandas code again and again. Sudokleanse turns each problem into a small, reusable class. You load the DataFrame (the puzzle), and each cleaner fixes one kind of problem until the data is solved.

## Features

| Feature | What it does |
|---|---|
| **Missing Value Handling** (`GridBlanks`) | Counts blank cells per column, then fills them with the mean, median or mode, or drops the rows. |
| **Duplicate Row Removal** (`GridRepeats`) | Finds repeated rows across all columns or chosen columns and keeps the first or last copy. |
| **Outlier Handling** (`GridAnomaly`) | Finds extreme numeric values with IQR or Z-score, then caps them or removes their rows. |
| **One-Step Pipeline** (`DokuCleaner`) | Runs the three cleaners in order and passes the cleaned data from one to the next. |
| **File Loading** (`load_data`) | Reads a `.csv`, `.tsv`, `.tsv`, `.xlsx`, `.xls`, `.json` or `.parquet` file into a DataFrame. |
| **Puzzle Report** (`PuzzleReport`) | Shows blanks filled, repeats removed and anomalies fixed, plus a "Solved", "Almost Solved" or "Needs Work" status. |

## Installation

Sudokleanse is not on PyPI yet, so install it from the repository:

```bash
git clone https://github.com/yangzie-debugged/Sudokleanse.git
cd Sudokleanse
python -m pip install -e .
# optional: Excel and Parquet support
python -m pip install -e ".[excel,parquet]"
```

This installs `pandas` and `numpy` too, and lets you `import sudokleanse` from any folder. It needs Python 3.9 or newer.

Once the package is published, this will become `pip install sudokleanse`.

```python
import sudokleanse
print(sudokleanse.__version__)
```

## Quick start

```python
import numpy as np
import pandas as pd
from sudokleanse import DokuCleaner

# 1. A messy dataset: blanks, repeated rows, and outliers (age 210, score 999)
raw_data = pd.DataFrame({
    "student_id": [101, 102, 103, 104, 105, 105, 106, 107, 108, 109, 110, 103],
    "name": ["Alice", "Bob", "Cara", "Dan", "Eli", "Eli", "Faye", "Gabe",
             "Hana", "Ivan", "Jules", "Cara"],
    "age": [20, 21, 19, np.nan, 22, 22, 20, 210, 21, 20, np.nan, 19],
    "score": [88.0, 91.5, 85.0, 90.0, np.nan, np.nan, 87.5, 92.0, 999.0, 89.0, 86.0, 85.0],
    "attendance": [95.0, 98.0, np.nan, 92.0, 90.0, 90.0, 96.0, 94.0, 91.0, 93.0, 97.0, np.nan],
})

# 2. Solve the puzzle
pipeline = DokuCleaner(
    raw_data,
    missing_strategy="median",
    outlier_method="iqr",
    outlier_action="cap",
    exclude_columns=["student_id"],  # never fill or cap IDs
)
cleaned = pipeline.run_all()
print(cleaned.shape)
# (10, 5)

# 3. Read the report
report = pipeline.get_report()
print(report)
# Filled 6 blanks | Removed 2 repeats | Fixed 2 anomaly

print(report.summary()["status"])
# Solved
```

`run_all()` returns a new, cleaned DataFrame. Your original DataFrame is never changed.

### Try the sample data

```python
from sudokleanse import DokuCleaner, load_sample_data

crime = load_sample_data()  # 230 rows, 21 columns
cleaned = DokuCleaner(crime).run_all()
```

### Use a single cleaner

Each cleaner also works on its own:

```python
from sudokleanse import GridBlanks, GridRepeats, GridAnomaly

df = pd.DataFrame({
    "student_id": [101, 102, 103, 103, 104],
    "score": [88.0, np.nan, 85.0, 85.0, 999.0],
})

GridBlanks(df, strategy="median").detect()
# {'student_id': 0, 'score': 1}

GridRepeats(df).detect()           # the repeated row (index 3)

anomaly = GridAnomaly(df, method="iqr")
anomaly.detect()
# {'student_id': [], 'score': [999.0]}

fixed = anomaly.clean()            # caps 999.0 and saves the result
```

Every cleaner has the same two steps: `detect()` shows what is wrong without changing anything, and `clean()` fixes it, saves the result inside the cleaner, and returns it.

## Options

| Class | Setting | Values | Default |
|---|---|---|---|
| `GridBlanks` | `strategy` | `"median"`, `"mean"`, `"mode"`, `"drop"` | `"median"` |
| `GridBlanks`, `GridAnomaly` | `exclude_columns` | a list of column names to leave alone | `None` |
| `GridRepeats` | `subset` | a list of column names, or `None` for all columns | `None` |
| `GridRepeats` | `keep` | `"first"`, `"last"` | `"first"` |
| `GridAnomaly` | `method` | `"iqr"`, `"zscore"` | `"iqr"` |
| `GridAnomaly` | `threshold` | a number greater than 0 | `1.5` for IQR, `3` for Z-score |
| `GridAnomaly` | `action` | `"cap"`, `"remove"` | `"cap"` |

`DokuCleaner` takes the same settings as `missing_strategy`, `duplicate_subset`, `duplicate_keep`, `outlier_method`, `outlier_threshold` `outlier_action` and `exclude_columns`. An invalid value raises a `ValueError`, and passing something that is not a DataFrame raises a `TypeError`.

> **To know:** the `"mean"` and `"median"` strategies fill numeric columns only, so blanks in text columns stay blank. Use `"mode"` to fill those too. Outlier detection looks at numeric columns only.

## How the report works

`run_all()` counts the problems before cleaning, runs the cleaners in this order, then counts the problems left:

1. Missing values (`GridBlanks`)
2. Duplicate rows (`GridRepeats`)
3. Outliers (`GridAnomaly`)

The report then gives the puzzle a status:

| Status | Meaning |
|---|---|
| **Solved** | No problems are left. |
| **Almost Solved** | Some problems remain, but at least half of them were fixed. |
| **Needs Work** | Fewer than half of the problems were fixed. |

`run_all()` always starts from your original data, so running it again gives the same result and the same report. Every outlier that is found is capped or removed in that single pass, so outliers never count as "left"; blanks that could not be filled (such as text columns with `"median"`) and repeats that remain do.

`report.summary()` returns every count as a dictionary: `blanks_filled`, `repeats_removed`, `anomaly_fixed`, `total_changes`, `problems_found`, `problems_left` and `status`. Two reports can be compared with `==`, `<`, `<=`, `>` and `>=`, which compare their total changes.

## Object-oriented design

| Concept | Where it appears |
|---|---|
| **Abstraction** | `SudoCleaner` is an abstract base class with abstract `detect()` and `clean()`. |
| **Inheritance** | `GridBlanks`, `GridRepeats` and `GridAnomaly` inherit from `SudoCleaner`. |
| **Polymorphism** | Each child overrides `detect()` and `clean()` for its own problem, yet all are called the same way. |
| **Encapsulation** | Protected attributes such as `_data`, `_strategy`, `_keep` and `_method`, with validated setters and a read-only `data` property that returns a copy. |
| **Composition** | `DokuCleaner` *has a* `GridBlanks`, a `GridRepeats`, a `GridAnomaly` and a `PuzzleReport`. |
| **Operator overloading** | `PuzzleReport` defines `__str__`, `__repr__`, `__eq__` and `__lt__` (`@total_ordering` adds the other comparisons). `SudoCleaner` defines `__repr__` and `__len__`. |

### UML class diagram

```mermaid
classDiagram
    class SudoCleaner {
        <<abstract>>
        -DataFrame _data
        +DataFrame data
        +set_data(data)
        +detect()* 
        +clean()* 
        +__repr__() str
        +__len__() int
    }
    class GridBlanks {
        -str _strategy
        +str strategy
        +detect() dict
        +clean() DataFrame
    }
    class GridRepeats {
        -list _subset
        -str _keep
        +str keep
        +detect() DataFrame
        +clean() DataFrame
    }
    class GridAnomaly {
        -str _method
        -float _threshold
        -str _action
        +str method
        +float threshold
        +str action
        +detect() dict
        +clean() DataFrame
    }
    class DokuCleaner {
        -GridBlanks _missing_handler
        -GridRepeats _duplicate_handler
        -GridAnomaly _outlier_handler
        -PuzzleReport _report
        +run_all() DataFrame
        +get_report() PuzzleReport
    }
    class PuzzleReport {
        -int _blanks_filled
        -int _repeats_removed
        -int _anomaly_fixed
        -int _problems_found
        -int _problems_left
        +int total_changes
        +summary() dict
        +__str__() str
        +__eq__(other) bool
        +__lt__(other) bool
    }
    SudoCleaner <|-- GridBlanks
    SudoCleaner <|-- GridRepeats
    SudoCleaner <|-- GridAnomaly
    DokuCleaner --> GridBlanks : has-a
    DokuCleaner --> GridRepeats : has-a
    DokuCleaner --> GridAnomaly : has-a
    DokuCleaner --> PuzzleReport : has-a
```

## Project structure

```
Sudokleanse/
├── sudokleanse/
│   ├── __init__.py        # public API and __version__
│   ├── base.py            # SudoCleaner (abstract base class)
│   ├── gridblanks.py      # GridBlanks (missing values)
│   ├── gridrepeats.py     # GridRepeats (duplicate rows)
│   ├── gridanomaly.py     # GridAnomaly (outliers)
│   ├── sudocleaner.py     # DokuCleaner (pipeline)
│   ├── puzzlereport.py    # PuzzleReport (results and comparison)
│   ├── utils.py           # load_data(), load_sample_data() and 9x9 grid helpers
│   └── sample_data/       # crime_dataset.csv
├── tests/                 # pytest unit tests, one file per module
├── .github/workflows/     # runs the tests on every push and pull request
├── demo.ipynb             # step-by-step demonstration
├── pyproject.toml         # package settings and version source
├── requirements.txt
├── LICENSE
└── README.md
```

## Demo

`demo.ipynb` walks through the whole library: messy dataset, each cleaner on its own (including IQR versus Z-score), the `DokuCleaner` pipeline, the report, a larger 1,000-row example, and the object-oriented design checks. It opens in Google Colab with the badge at the top of the notebook.

## Running the tests

```bash
python -m pip install -e ".[test]"
python -m pytest -v
```

Run the command from the project folder. The tests live in `tests/`, one file per module.

## Authors

- Rania Catherine Louise D. Row: project lead
- Jezel P. Maglasang: `GridBlanks` `utils.py`, `sudocleaner.py`
- Gian Falco A. Sicat: `Gridrepeats`,  `test_base.py`, `test_puzzlereport`
- French Joy G. Enopia: `DokuCleaner`, `PuzzleReport`, `demonstration`
- Yesha R. Tagalongan: `documentation`, `README.md`

Created as an Object-Oriented Programming course project.

## License

Released under the [MIT License](LICENSE).
