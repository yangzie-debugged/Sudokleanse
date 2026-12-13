"""the scorecard that says what the pipeline changed."""

from __future__ import annotations

from functools import total_ordering


@total_ordering
class PuzzleReport:
    """Stores cleaning metrics and status for a Sudokleanse pipeline run."""

    def __init__(
        self,
        blanks_filled: int = 0,
        repeats_removed: int = 0,
        anomaly_fixed: int = 0,
        problems_found: int = 0,
        problems_left: int = 0,
    ) -> None:
        """Store the counts from one pipeline run.

        Args:
            blanks_filled: Blank cells that were filled or dropped.
            repeats_removed: Repeated rows that were removed.
            anomaly_fixed: Outlier values that were capped or removed.
            problems_found: Problems counted before cleaning.
            problems_left: Problems still left after cleaning.
        """
        self._blanks_filled: int = int(blanks_filled)
        self._repeats_removed: int = int(repeats_removed)
        self._anomaly_fixed: int = int(anomaly_fixed)
        self._problems_found: int = int(problems_found)
        self._problems_left: int = int(problems_left)

    @property
    def total_changes(self) -> int:
        """Read-only total of blanks filled, repeats removed, and anomaly fixed."""
        return self._blanks_filled + self._repeats_removed + self._anomaly_fixed

    def _get_status(self) -> str:
        """Determine the puzzle status tier based on remaining problems."""
        if self._problems_left == 0:
            return "Solved"

        problems_fixed = self._problems_found - self._problems_left
        if self._problems_found > 0 and problems_fixed >= (self._problems_found / 2):
            return "Almost Solved"

        return "Needs Work"

    def summary(self) -> dict[str, int | str]:
        """Return a dictionary containing all counts and the status tier."""
        return {
            "blanks_filled": self._blanks_filled,
            "repeats_removed": self._repeats_removed,
            "anomaly_fixed": self._anomaly_fixed,
            "total_changes": self.total_changes,
            "problems_found": self._problems_found,
            "problems_left": self._problems_left,
            "status": self._get_status(),
        }

    def __str__(self) -> str:
        """Return a short, readable one-line summary."""
        return (
            f"Filled {self._blanks_filled} blanks | "
            f"Removed {self._repeats_removed} repeats | "
            f"Fixed {self._anomaly_fixed} anomaly"
        )

    def __repr__(self) -> str:
        """Return a technical string that shows every stored count."""
        return (
            f"PuzzleReport(blanks_filled={self._blanks_filled}, "
            f"repeats_removed={self._repeats_removed}, "
            f"anomaly_fixed={self._anomaly_fixed}, "
            f"problems_found={self._problems_found}, "
            f"problems_left={self._problems_left})"
        )

    def __eq__(self, other: object) -> bool:
        """Return True if both reports made the same number of changes."""
        if not isinstance(other, PuzzleReport):
            return NotImplemented
        return self.total_changes == other.total_changes

    def __lt__(self, other: object) -> bool:
        """Return True if this report made fewer changes than the other.

        total_ordering fills in <=, > and >= from == and <.
        """
        if not isinstance(other, PuzzleReport):
            return NotImplemented
        return self.total_changes < other.total_changes
