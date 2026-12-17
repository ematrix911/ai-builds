"""Small command line budget tool.

Usage:
  python budget.py report TRANSACTIONS.csv --rules RULES.json --month YYYY-MM [--html OUT.html]
"""

import argparse
import csv
import datetime
import json
import re
import sys
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from html import escape

OTHER = "Other"
COLUMNS = ("date", "description", "amount")
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
AMOUNT_RE = re.compile(r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)")


class BudgetError(Exception):
    """A problem to report to the user."""


@dataclass(frozen=True)
class Transaction:
    date: datetime.date
    description: str
    amount: Decimal


@dataclass
class Summary:
    month: str
    spending: dict[str, Decimal]
    total_spent: Decimal
    income: Decimal


def load_rules(path) -> dict[str, list[str]]:
    """Read the category -> keywords rules, keeping file order."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            rules = json.load(f)
    except OSError as exc:
        raise BudgetError(f"cannot read rules file {path}: {exc.strerror or exc}") from exc
    except UnicodeDecodeError as exc:
        raise BudgetError(f"rules file {path} is not valid UTF-8") from exc
    except json.JSONDecodeError as exc:
        raise BudgetError(f"rules file {path} is not valid JSON: {exc}") from exc

    if not isinstance(rules, dict):
        raise BudgetError(f"rules file {path} must be a JSON object of category: [keywords]")
    for category, keywords in rules.items():
        if not isinstance(keywords, list) or not all(isinstance(k, str) for k in keywords):
            raise BudgetError(f"rules file {path}: {category!r} must be a list of strings")
    return rules


def read_records(path):
    """Yield (starting line number, cells) for each non-blank CSV record."""
    start = 1
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            # strict: an unclosed quote is an error instead of swallowing later rows.
            reader = csv.reader(f, strict=True)
            for cells in reader:
                if any(cell.strip() for cell in cells):
                    yield start, cells
                start = reader.line_num + 1
    except OSError as exc:
        raise BudgetError(f"cannot read transactions file {path}: {exc.strerror or exc}") from exc
    except UnicodeDecodeError as exc:
        raise BudgetError(f"transactions file {path} is not valid UTF-8") from exc
    except csv.Error as exc:
        raise BudgetError(f"line {start}: malformed CSV: {exc}") from exc


def parse_date(text, line) -> datetime.date:
    """Parse a real YYYY-MM-DD date."""
    # fromisoformat alone also accepts forms such as 20240131 and 2024-W05-3.
    if DATE_RE.fullmatch(text):
        try:
            return datetime.date.fromisoformat(text)
        except ValueError:
            pass
    raise BudgetError(f"line {line}: date is not a valid YYYY-MM-DD date: {text!r}")


def parse_amount(text, line) -> Decimal:
    """Parse a plain signed decimal number."""
    # Decimal alone also accepts nan, inf, exponents and underscores.
    if not AMOUNT_RE.fullmatch(text):
        raise BudgetError(f"line {line}: amount is not a number: {text!r}")
    return Decimal(text)


def load_transactions(path) -> list[Transaction]:
    """Read and validate every transaction in the CSV file."""
    records = read_records(path)
    _, header = next(records, (1, []))
    names = [name.strip().lower() for name in header]
    missing = [column for column in COLUMNS if column not in names]
    if missing:
        raise BudgetError(f"transactions file {path} is missing column(s): {', '.join(missing)}")
    positions = [names.index(column) for column in COLUMNS]

    transactions = []
    for line, cells in records:
        # A short row reads as having empty cells at the end.
        date, description, amount = (
            cells[i].strip() if i < len(cells) else "" for i in positions
        )
        transactions.append(
            Transaction(parse_date(date, line), description, parse_amount(amount, line))
        )
    return transactions


def categorize(description, rules) -> str:
    """Return the first category with a keyword found in the description."""
    text = description.casefold()
    for category, keywords in rules.items():
        if any(k.strip() and k.casefold() in text for k in keywords):
            return category
    return OTHER


def summarize(transactions, rules, month) -> Summary:
    """Total one month's income and its spending per category."""
    income = Decimal("0")
    totals = {}
    for t in transactions:
        if t.date.isoformat()[:7] != month:
            continue
        if t.amount > 0:
            income += t.amount
        elif t.amount < 0:
            category = categorize(t.description, rules)
            totals[category] = totals.get(category, Decimal("0")) - t.amount

    order = [category for category in rules if category != OTHER] + [OTHER]
    spending = {category: totals[category] for category in order if category in totals}
    return Summary(month, spending, sum(spending.values(), Decimal("0")), income)


REPORT_CSS = """\
:root { color-scheme: light dark; --bg: #fff; --text: #1c1c1c; --muted: #595959; --line: #d0d0d0; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #181818; --text: #ededed; --muted: #b0b0b0; --line: #444; }
}
body { margin: 0 auto; max-width: 36rem; padding: 1.5rem 1rem; background: var(--bg);
  color: var(--text); font: 1rem/1.5 system-ui, sans-serif; }
h1 { margin: 0 0 1rem; font-size: 1.5rem; line-height: 1.25; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: 0.5rem 0; border-bottom: 1px solid var(--line); text-align: left;
  vertical-align: top; font-weight: normal; overflow-wrap: anywhere; }
thead th { color: var(--muted); font-size: 0.875rem; }
.amount { padding-left: 1rem; text-align: right; white-space: nowrap;
  font-variant-numeric: tabular-nums; }
dl { margin: 1.5rem 0 0; font-size: 1.125rem; font-weight: 600; }
dl div { display: flex; justify-content: space-between; padding: 0.25rem 0; }
dd { margin: 0; }"""


def format_money(amount: Decimal) -> str:
    """Format an amount like 1,234.50, rounding half up."""
    rounded = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if rounded == 0:
        rounded = abs(rounded)  # avoid "-0.00"
    return f"{rounded:,.2f}"


def render_text(summary: Summary) -> str:
    """Return the plain-text report."""
    lines = [f"{name}: {format_money(amount)}" for name, amount in summary.spending.items()]
    lines.append(f"Total spent: {format_money(summary.total_spent)}")
    lines.append(f"Income: {format_money(summary.income)}")
    return "\n".join(lines)


def render_html(summary: Summary) -> str:
    """Return the report as a self-contained HTML page."""
    month = escape(summary.month)
    if summary.spending:
        rows = "\n".join(
            f'<tr><th scope="row">{escape(name)}</th>'
            f'<td class="amount">{format_money(amount)}</td></tr>'
            for name, amount in summary.spending.items()
        )
        spending = f"""\
<table>
<thead><tr><th scope="col">Category</th><th scope="col" class="amount">Spent</th></tr></thead>
<tbody>
{rows}
</tbody>
</table>"""
    else:
        spending = "<p>No spending this month.</p>"

    return f"""\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Budget report {month}</title>
<style>
{REPORT_CSS}
</style>
</head>
<body>
<main>
<h1>Budget report {month}</h1>
{spending}
<dl>
<div><dt>Total spent</dt><dd class="amount">{format_money(summary.total_spent)}</dd></div>
<div><dt>Income</dt><dd class="amount">{format_money(summary.income)}</dd></div>
</dl>
</main>
</body>
</html>
"""


def month_arg(value: str) -> str:
    """Validate a --month value such as 2025-03."""
    if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", value):
        raise argparse.ArgumentTypeError(f"expected YYYY-MM, got {value!r}")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="budget.py", description="Small budget tool.")
    commands = parser.add_subparsers(dest="command", required=True)
    report = commands.add_parser("report", help="summarize one month of transactions")
    report.add_argument("transactions", metavar="TRANSACTIONS.csv")
    report.add_argument("--rules", required=True, metavar="RULES.json")
    report.add_argument("--month", required=True, type=month_arg, metavar="YYYY-MM")
    report.add_argument("--html", metavar="OUT.html", help="also write an HTML report")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        rules = load_rules(args.rules)
        transactions = load_transactions(args.transactions)
        summary = summarize(transactions, rules, args.month)
        if args.html:
            try:
                with open(args.html, "w", encoding="utf-8") as out:
                    out.write(render_html(summary))
            except OSError as exc:
                raise BudgetError(f"cannot write {args.html}: {exc.strerror}") from exc
    except BudgetError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(render_text(summary))
    return 0


if __name__ == "__main__":
    # Windows pipes default to a legacy code page that cannot print every name.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
