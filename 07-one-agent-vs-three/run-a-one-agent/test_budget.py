import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import budget

RULES = '{"Food": ["swiggy", "cafe"], "Travel": ["uber", "swiggy genie"], "Rent": ["rent"]}'

TRANSACTIONS = """date,description,amount
2026-01-01,January Rent,-15000
2026-01-03,SWIGGY Order 12,-1000.10
2026-01-04,"Corner Cafe, Pune",-234.40
2026-01-05,Uber trip,-300
2026-01-06,Swiggy Genie,-0.20
2026-01-07,Bookshop,-450.5
2026-01-31,Salary,50000
2026-01-31,Swiggy refund,100.25
2026-02-01,Swiggy,-999
2025-01-01,Swiggy,-888
"""

EXPECTED = """Food: 1,234.70
Travel: 300.00
Rent: 15,000.00
Other: 450.50
Total spent: 16,985.20
Income: 50,100.25
"""


class ReportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def args(self, transactions, month="2026-01", rules=RULES, extra=()):
        csv_path, rules_path = self.dir / "t.csv", self.dir / "r.json"
        csv_path.write_text(transactions, encoding="utf-8")
        rules_path.write_text(rules, encoding="utf-8")
        return ["report", str(csv_path), "--rules", str(rules_path), "--month", month, *extra]

    def run_report(self, *args, **kwargs):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = budget.main(self.args(*args, **kwargs))
        return code, out.getvalue(), err.getvalue()

    def assert_fails(self, message, *args, **kwargs):
        code, out, err = self.run_report(*args, **kwargs)
        self.assertEqual((code, out), (1, ""))
        self.assertIn(message, err)

    def test_report(self):
        # Covers month filter, case, first matching category, Other and income.
        self.assertEqual(self.run_report(TRANSACTIONS), (0, EXPECTED, ""))

    def test_command_line(self):
        def run(transactions):
            return subprocess.run(
                [sys.executable, budget.__file__, *self.args(transactions)],
                capture_output=True, text=True,
            )

        good = run(TRANSACTIONS)
        self.assertEqual((good.returncode, good.stdout), (0, EXPECTED))
        bad = run("date,description,amount\n2026-01-01,x,abc\n")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("line 2", bad.stderr)

    def test_month_without_rows(self):
        empty = (0, "Total spent: 0.00\nIncome: 0.00\n", "")
        self.assertEqual(self.run_report(TRANSACTIONS, month="2030-01"), empty)
        self.assertEqual(self.run_report("date,description,amount\n"), empty)

    def test_amount_not_a_number(self):
        for amount in ("abc", "", "nan", "inf", '"1,000"'):
            with self.subTest(amount=amount):
                self.assert_fails(
                    "line 3: amount is not a number",
                    f"date,description,amount\n2026-01-01,ok,-1\n2026-01-02,bad,{amount}\n",
                )

    def test_bad_amount_outside_month_is_still_an_error(self):
        self.assert_fails("line 2", "date,description,amount\n2025-06-01,x,abc\n")

    def test_line_number_counts_blank_and_multiline_rows(self):
        self.assert_fails(
            "line 5:",
            'date,description,amount\n\n2026-01-01,"two\nlines",-1\n2026-01-02,"a\nb",abc\n',
        )

    def test_malformed_rows(self):
        for row, message in (
            ("2026-01-01,Shop,-1,234.50", "line 2: expected 3 columns, found 4"),
            ("2026-01-01,Shop", "line 2: expected 3 columns, found 2"),
            ("01/02/2026,Shop,-5", "line 2: date is not YYYY-MM-DD"),
        ):
            with self.subTest(row=row):
                self.assert_fails(message, f"date,description,amount\n{row}\n")

    def test_missing_column(self):
        self.assert_fails("missing column(s): amount", "date,description\n")

    def test_invalid_rules(self):
        for rules in ("{", "[]", '{"Food": "swiggy"}', '{"Food": [""]}'):
            with self.subTest(rules=rules):
                self.assert_fails("r.json", TRANSACTIONS, rules=rules)

    def test_file_with_byte_order_mark(self):
        code, out, _ = self.run_report("﻿" + TRANSACTIONS)
        self.assertEqual((code, out), (0, EXPECTED))

    def test_invalid_month(self):
        for month in ("2026-13", "2026-1", "Jan"):
            with self.subTest(month=month), self.assertRaises(SystemExit) as caught:
                self.run_report(TRANSACTIONS, month=month)
            self.assertEqual(caught.exception.code, 2)

    def test_html(self):
        page = self.dir / "out.html"
        code, out, _ = self.run_report(
            TRANSACTIONS,
            rules='{"Food & <Drink>": ["swiggy", "cafe"]}',
            extra=["--html", str(page)],
        )
        self.assertEqual(code, 0)
        text = page.read_text(encoding="utf-8")
        self.assertIn("Food &amp; &lt;Drink&gt;", text)
        self.assertNotIn("<Drink>", text)
        for line in out.splitlines():
            self.assertIn(f"<td>{line.rsplit(': ', 1)[1]}</td>", text)


if __name__ == "__main__":
    unittest.main()
