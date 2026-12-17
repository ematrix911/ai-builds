"""Monthly budget report from a CSV of transactions.

Usage:
    python budget.py report TRANSACTIONS.csv --rules RULES.json --month YYYY-MM [--html OUT.html]
"""

import argparse
import csv
import html
import json
import re
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation

COLUMNS = ("date", "description", "amount")
OTHER = "Other"


class BudgetError(Exception):
    """A problem with the input, reported to the user without a traceback."""


def load_rules(path):
    """Return {category: [keywords]}, keeping the order of the file."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            rules = json.load(f)
    except ValueError as e:  # bad JSON or bad encoding
        raise BudgetError(f"{path}: not valid JSON: {e}")
    if not isinstance(rules, dict):
        raise BudgetError(f"{path}: expected an object of category: [keywords]")
    for category, keywords in rules.items():
        if not isinstance(keywords, list) or not all(
            isinstance(k, str) and k.strip() for k in keywords
        ):
            raise BudgetError(
                f"{path}: category {category!r} must be a list of non-empty keywords"
            )
    return {c: [k.casefold() for k in keywords] for c, keywords in rules.items()}


def read_transactions(path):
    """Yield (month, description, amount) for every row, validating each one."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            header = [name.strip().lower() for name in next(reader, [])]
            missing = [c for c in COLUMNS if c not in header]
            if missing:
                raise BudgetError(f"{path}: missing column(s): {', '.join(missing)}")
            positions = [header.index(c) for c in COLUMNS]

            # A quoted field can span lines, so report the line a row starts on.
            line = reader.line_num + 1
            for row in reader:
                if any(field.strip() for field in row):
                    yield parse_row(row, len(header), positions, f"{path}, line {line}")
                line = reader.line_num + 1
    except (UnicodeDecodeError, csv.Error) as e:
        raise BudgetError(f"{path}: cannot read as a UTF-8 CSV file: {e}")


def parse_row(row, width, positions, where):
    # An unquoted comma, as in 1,234.50, would otherwise be read as a wrong amount.
    if len(row) < width or any(field.strip() for field in row[width:]):
        raise BudgetError(f"{where}: expected {width} columns, found {len(row)}")
    date, description, raw_amount = (row[i].strip() for i in positions)
    try:
        amount = Decimal(raw_amount)
    except InvalidOperation:
        amount = None
    if amount is None or not amount.is_finite():
        raise BudgetError(f"{where}: amount is not a number: {raw_amount!r}")
    try:
        month = datetime.strptime(date, "%Y-%m-%d").strftime("%Y-%m")
    except ValueError:
        raise BudgetError(f"{where}: date is not YYYY-MM-DD: {date!r}")
    return month, description, amount


def categorize(description, rules):
    text = description.casefold()
    for category, keywords in rules.items():
        if any(k in text for k in keywords):
            return category
    return OTHER


def summarize(transactions, rules, month):
    """Return ([(category, spent)], total_spent, income) for one month.

    Categories follow the order of the rules, with Other last, and are left
    out when nothing was spent on them.
    """
    spent = {category: Decimal(0) for category in rules if category != OTHER}
    spent[OTHER] = Decimal(0)
    income = Decimal(0)
    for row_month, description, amount in transactions:
        if row_month != month:
            continue
        if amount > 0:
            income += amount
        else:
            spent[categorize(description, rules)] += abs(amount)
    categories = [(c, value) for c, value in spent.items() if value]
    return categories, sum(spent.values()), income


def money(value):
    return f"{value:,.2f}"


def render_text(categories, total, income):
    lines = [f"{name}: {money(value)}" for name, value in categories]
    lines += [f"Total spent: {money(total)}", f"Income: {money(income)}"]
    return "\n".join(lines)


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Budget report {month}</title>
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font: 16px/1.5 system-ui, sans-serif; max-width: 34rem; margin: 3rem auto; padding: 0 1rem; }}
  h1 {{ font-size: 1.5rem; margin: 0 0 1.5rem; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th, td {{ padding: .6rem 0; border-bottom: 1px solid #8884; text-align: left; font-weight: normal; overflow-wrap: anywhere; }}
  th:last-child, td {{ text-align: right; padding-left: 1rem; font-variant-numeric: tabular-nums; white-space: nowrap; }}
  thead th {{ font-size: .875rem; opacity: .7; }}
  tfoot th, tfoot td {{ font-weight: 600; }}
  tfoot tr:first-child > * {{ border-top: 2px solid #8888; }}
</style>
</head>
<body>
<h1>Budget report {month}</h1>
<table>
<thead><tr><th scope="col">Category</th><th scope="col">Amount</th></tr></thead>
<tbody>
{rows}
</tbody>
<tfoot>
{footer}
</tfoot>
</table>
</body>
</html>
"""


def render_html(month, categories, total, income):
    def row(name, value):
        return f'<tr><th scope="row">{html.escape(name)}</th><td>{money(value)}</td></tr>'

    return HTML_PAGE.format(
        month=month,
        rows="\n".join(row(name, value) for name, value in categories),
        footer="\n".join([row("Total spent", total), row("Income", income)]),
    )


def month_arg(value):
    if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", value):
        raise argparse.ArgumentTypeError(f"{value!r} is not a month in the form YYYY-MM")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description="Small command line budget tool.")
    commands = parser.add_subparsers(dest="command", required=True)
    report = commands.add_parser("report", help="summarize one month of transactions")
    report.add_argument("transactions", metavar="TRANSACTIONS.csv")
    report.add_argument("--rules", required=True, metavar="RULES.json")
    report.add_argument("--month", required=True, type=month_arg, metavar="YYYY-MM")
    report.add_argument("--html", metavar="OUT.html", help="also write an HTML page")
    args = parser.parse_args(argv)

    try:
        rules = load_rules(args.rules)
        summary = summarize(read_transactions(args.transactions), rules, args.month)
        print(render_text(*summary))
        if args.html:
            with open(args.html, "w", encoding="utf-8") as f:
                f.write(render_html(args.month, *summary))
    except (BudgetError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Redirected output on Windows may not be able to encode every category name.
    sys.stdout.reconfigure(errors="replace")
    sys.exit(main())
