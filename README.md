## **Sudokleanse**
is an object-oriented Python library that cleans messy pandas DataFrames like solving a Sudoku puzzle. It fills missing values, removes duplicate rows, and fixes outliers using IQR or Z-score. Everything runs in one pipeline and ends with a puzzle report that shows how many blanks were filled, repeats removed, and misfits fixed. It is built with inheritance, encapsulation, polymorphism, and composition, and is easy to use in scripts and notebooks. 

## **Overview**
Load a messy DataFrame (the puzzle), then let Sudokleanse solve it:

- Missing values filled with the mean, median, or mode, or the rows dropped
- Duplicate rows removed, across all columns or only chosen columns
- Outliers found with IQR or Z-score, then capped or removed
- One pipeline that runs every cleaner in order
- A puzzle report with blanks filled, repeats removed, misfits fixed, and a "Solved" status

Built with inheritance, encapsulation, polymorphism, and composition. It needs Python 3.9 or newer and pandas.

## Installation
You need Python 3.8 or 3.9 for this. You have to install Sudokleanse from GitHub:


Contributors
This project was made possible by the following contributors:

Project Lead & Core Architecture
Rania Catherine Louise D. Row (row.rania02@gmail.com)
Project lead
Module Development
Jezel Maglasang (maglasang.jezel026@gmail.com)
Responsible for the implementation of Scaler, MissingValueHandler, Encoder, and FeatureGenerator.
French Joy G. Enopia (enopia.fj@gmail.com)
Responsible for the implementation of DokuCleaner, PuzzleReport, core pipeline integration, and unit testing.
Yesha R. Tagalongan (eyshatags@gmail.com)
Responsible for the creation and refinement of all user-facing documentation.
NAME
Responsible for the creation and refinement of all user-facing documentation.

License
This project is licensed under the MIT License. See the LICENSE file for details.
