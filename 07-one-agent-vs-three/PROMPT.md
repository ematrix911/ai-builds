# Job given to both runs (identical text)

Build a small command line budget tool in this folder. Only the Python standard library.

File: budget.py. Usage:
  python budget.py report TRANSACTIONS.csv --rules RULES.json --month YYYY-MM [--html OUT.html]

- The CSV has the columns date,description,amount. Amount is negative for money spent and positive for income.
- RULES.json maps a category name to a list of lowercase keywords, for example {"Food": ["swiggy"]}. A transaction goes to the first category whose keyword appears in its description, ignoring case. Anything else goes to "Other".
- Only rows from the given month count. Income is the sum of positive amounts. Spending is grouped by category.
- Print one line per category as "Name: 1,234.50" (thousands separators, two decimals), then "Total spent: ..." and "Income: ...".
- With --html also write a clean readable HTML page with the same figures.
- A row with an amount that is not a number: print an error that names the line number in the CSV, and exit with code 1.
- A month with no rows prints "Total spent: 0.00" and exits with code 0.
- Add tests in test_budget.py using unittest and run them once so they pass.

Do not ask me questions. Finish when the tool and its tests work.
