import unittest
from sudokleanse.puzzlereport import PuzzleReport


class TestPuzzleReport(unittest.TestCase):
    def setUp(self):
        self.report_solved = PuzzleReport(
            blanks_filled=5,
            repeats_removed=2,
            anomaly_fixed=3,
            problems_found=10,
            problems_left=0,
        )
        self.report_almost = PuzzleReport(
            blanks_filled=3,
            repeats_removed=2,
            anomaly_fixed=0,
            problems_found=10,
            problems_left=5,
        )
        self.report_needs_work = PuzzleReport(
            blanks_filled=1,
            repeats_removed=1,
            anomaly_fixed=0,
            problems_found=10,
            problems_left=8,
        )

    def test_total_changes_property(self):
        self.assertEqual(self.report_solved.total_changes, 10)
        self.assertEqual(self.report_almost.total_changes, 5)

    def test_summary_status_tiers(self):
        self.assertEqual(self.report_solved.summary()["status"], "Solved")
        self.assertEqual(self.report_almost.summary()["status"], "Almost Solved")
        self.assertEqual(self.report_needs_work.summary()["status"], "Needs Work")

    def test_str_representation(self):
        output = str(self.report_solved)
        self.assertIn("Filled 5 blanks", output)
        self.assertIn("Removed 2 repeats", output)
        self.assertIn("Fixed 3 anomaly", output)

    def test_equality_and_less_than(self):
        duplicate_total_report = PuzzleReport(
            blanks_filled=4,
            repeats_removed=4,
            anomaly_fixed=2,
            problems_found=10,
            problems_left=0,
        )
        self.assertEqual(self.report_solved, duplicate_total_report)
        self.assertLess(self.report_almost, self.report_solved)


if __name__ == "__main__":
    unittest.main()
