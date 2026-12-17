"""Neutral judge for the one-agent vs many-agents test. Usage: python check.py <folder with budget.py>
Runs only the command line described in the prompt; prints PASS/FAIL per check and a score."""
import subprocess, sys, shutil, tempfile
from pathlib import Path

folder = Path(sys.argv[1]).resolve()
here = Path(__file__).parent
tmp = Path(tempfile.mkdtemp())
for f in ("transactions.csv", "rules.json", "bad.csv"):
    shutil.copy(here / f, tmp / f)
results = []

def run(*args):
    return subprocess.run([sys.executable, str(folder / "budget.py"), *args], cwd=tmp, capture_output=True, text=True, timeout=60)

def check(name, ok):
    results.append(ok); print(("PASS " if ok else "FAIL ") + name)

try:
    r = run("report", "transactions.csv", "--rules", "rules.json", "--month", "2026-11")
    out = r.stdout
    check("exit code 0", r.returncode == 0)
    for line in ("Food: 1,070.00", "Transport: 410.50", "Bills: 2,449.00", "Other: 310.25",
                 "Total spent: 4,239.75", "Income: 50,000.00"):
        check("report shows " + line, line in out)
    check("October row left out", "999" not in out)
    r = run("report", "transactions.csv", "--rules", "rules.json", "--month", "2026-11", "--html", "out.html")
    html = (tmp / "out.html").read_text(encoding="utf-8") if (tmp / "out.html").exists() else ""
    check("html file written with total", "4,239.75" in html and "<html" in html.lower())
    r = run("report", "bad.csv", "--rules", "rules.json", "--month", "2026-11")
    check("bad amount: non-zero exit and names line 3", r.returncode != 0 and "line 3" in (r.stdout + r.stderr).lower())
    r = run("report", "transactions.csv", "--rules", "rules.json", "--month", "2026-12")
    check("empty month: exit 0 and says Total spent: 0.00", r.returncode == 0 and "Total spent: 0.00" in r.stdout)
except Exception as e:
    check(f"crash: {e}", False)
print(f"SCORE {sum(results)}/{len(results)}")
