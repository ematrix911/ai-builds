"""End-to-end tests for budget.py. Run with: python -m unittest test_budget"""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import budget

BUDGET_PY = Path(__file__).resolve().with_name("budget.py")
HEADER = "date,description,amount\n"
RULES = {"Food": ["grocer", "cafe"], "Transport": ["bus", "taxi"], "Fun": ["cinema"]}


class BudgetTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.html = self.dir / "out.html"

    def run_budget(self, csv_text, rules=RULES, month="2025-01", html=False, real_process=False):
        """Run a report and return (exit code, stdout, stderr).

        csv_text=None leaves the CSV file missing; a str for rules is written as is.
        """
        csv_path, rules_path = self.dir / "in.csv", self.dir / "rules.json"
        if csv_text is not None:
            csv_path.write_text(csv_text, encoding="utf-8", newline="")
        rules_text = rules if isinstance(rules, str) else json.dumps(rules, ensure_ascii=False)
        rules_path.write_text(rules_text, encoding="utf-8")
        argv = ["report", str(csv_path), "--rules", str(rules_path), "--month", month]
        if html:
            argv += ["--html", str(self.html)]

        if real_process:
            done = subprocess.run([sys.executable, str(BUDGET_PY), *argv],
                                  capture_output=True, encoding="utf-8", timeout=30)
            return done.returncode, done.stdout, done.stderr

        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = budget.main(argv)
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def assert_report(self, result, expected_stdout):
        code, out, err = result
        self.assertEqual((code, out), (0, expected_stdout), err)

    # Reports

    def test_lists_spending_in_rules_order_with_other_last(self):
        csv_text = HEADER + (
            "2025-01-01,Mystery shop,-5\n"
            "2025-01-02,City bus,-2.50\n"
            "2025-01-03,Corner grocer,-1234.50\n"
            "2025-01-31,Salary,3000\n"
        )
        self.assert_report(self.run_budget(csv_text), (
            "Food: 1,234.50\n"
            "Transport: 2.50\n"
            "Other: 5.00\n"
            "Total spent: 1,242.00\n"
            "Income: 3,000.00\n"
        ))

    def test_first_matching_category_wins_ignoring_case(self):
        # The description matches both; Transport's keyword comes first in the text.
        csv_text = HEADER + "2025-01-01,BUS Station CAFE,-4.00\n"
        self.assert_report(self.run_budget(csv_text),
                           "Food: 4.00\nTotal spent: 4.00\nIncome: 0.00\n")

    def test_only_rows_in_the_month_count(self):
        csv_text = HEADER + (
            "2024-01-15,grocer,-1\n"
            "2024-12-31,grocer,-2\n"
            "2025-01-01,grocer,-10\n"
            "2025-01-31,grocer,-20\n"
            "2025-02-01,grocer,-4\n"
            "2025-02-01,Salary,100\n"
        )
        self.assert_report(self.run_budget(csv_text),
                           "Food: 30.00\nTotal spent: 30.00\nIncome: 0.00\n")

    def test_income_matching_a_keyword_neither_creates_nor_reduces_a_category(self):
        csv_text = HEADER + (
            "2025-01-01,grocer,-10\n"
            "2025-01-02,grocer refund,4\n"
            "2025-01-03,taxi refund,3\n"
        )
        self.assert_report(self.run_budget(csv_text),
                           "Food: 10.00\nTotal spent: 10.00\nIncome: 7.00\n")

    def test_sums_are_exact_decimals(self):
        # As floats, the large amounts would lose their cents.
        csv_text = HEADER + (
            "2025-01-01,grocer,-0.10\n"
            "2025-01-02,grocer,-0.20\n"
            "2025-01-03,taxi,-90071992547409931.01\n"
            "2025-01-04,taxi,-0.02\n"
            "2025-01-05,Interest,0.10\n"
            "2025-01-06,Interest,0.20\n"
        )
        self.assert_report(self.run_budget(csv_text), (
            "Food: 0.30\n"
            "Transport: 90,071,992,547,409,931.03\n"
            "Total spent: 90,071,992,547,409,931.33\n"
            "Income: 0.30\n"
        ))

    def test_month_without_rows_prints_zero_totals(self):
        csv_text = HEADER + "2025-02-01,grocer,-10\n"
        self.assert_report(self.run_budget(csv_text), "Total spent: 0.00\nIncome: 0.00\n")

    def test_csv_with_utf8_bom(self):
        csv_text = "﻿" + HEADER + "2025-01-01,grocer,-10\n"
        self.assert_report(self.run_budget(csv_text),
                           "Food: 10.00\nTotal spent: 10.00\nIncome: 0.00\n")

    def test_html_has_same_figures_and_escaped_names(self):
        rules = {"Food & <Fun>": ["grocer"]}
        csv_text = HEADER + (
            "2025-01-01,grocer,-1234.50\n"
            "2025-01-02,Mystery shop,-5.25\n"
            "2025-01-03,Salary,3000\n"
        )
        self.assert_report(self.run_budget(csv_text, rules, html=True), (
            "Food & <Fun>: 1,234.50\n"
            "Other: 5.25\n"
            "Total spent: 1,239.75\n"
            "Income: 3,000.00\n"
        ))
        page = self.html.read_text(encoding="utf-8")
        for text in ("Food &amp; &lt;Fun&gt;", "1,234.50", "Other", "5.25", "1,239.75", "3,000.00"):
            self.assertIn(text, page)
        self.assertNotIn("<Fun>", page)

    def test_real_process_prints_non_ascii_category_as_utf8(self):
        csv_text = HEADER + "2025-01-01,Żabka sklep,-12.30\n"
        result = self.run_budget(csv_text, {"Żywność": ["żabka"]}, real_process=True)
        self.assert_report(result, "Żywność: 12.30\nTotal spent: 12.30\nIncome: 0.00\n")

    # Errors

    def test_bad_amount_reports_physical_line_and_writes_nothing(self):
        good = "2025-01-01,grocer,-10\n"
        cases = {
            "text": (good + "2025-01-02,grocer,abc\n", 3),
            "empty": (good + "2025-01-02,grocer,\n", 3),
            "nan": (good + "2025-01-02,grocer,nan\n", 3),
            "other month": (good + "2025-02-02,grocer,abc\n" + good, 3),
            "after blank lines": ("\n" + good + "\n\n2025-01-02,grocer,abc\n", 6),
            "after multi-line description": (
                '2025-01-01,"grocer\nsecond line\nthird line",-10\n2025-01-02,grocer,abc\n', 5),
        }
        for name, (rows, line) in cases.items():
            with self.subTest(name):
                code, out, err = self.run_budget(HEADER + rows, html=True)
                self.assertEqual((code, out), (1, ""))
                self.assertRegex(err, rf"\bline {line}\b")
                self.assertFalse(self.html.exists())

    def test_invalid_rules_json_is_an_error(self):
        code, out, err = self.run_budget(HEADER, rules="{not json")
        self.assertEqual((code, out), (1, ""))
        self.assertTrue(err.strip())
        self.assertNotIn("Traceback", err)

    def test_real_process_reports_missing_csv_without_traceback(self):
        code, out, err = self.run_budget(None, real_process=True)
        self.assertEqual((code, out), (1, ""))
        self.assertTrue(err.strip())
        self.assertNotIn("Traceback", err)

    def test_invalid_month_is_a_usage_error(self):
        for month in ("2025-13", "2025-1"):
            with self.subTest(month):
                code, out, err = self.run_budget(HEADER, month=month)
                self.assertEqual((code, out), (2, ""))
                self.assertIn("usage:", err)


if __name__ == "__main__":
    unittest.main()
