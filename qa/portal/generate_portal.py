from pathlib import Path
from datetime import datetime, timezone
import html
import xml.etree.ElementTree as ET

ROOT = Path("portal")
REPORTS = ROOT / "reports" / "latest"
ROOT.mkdir(exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

rows = []
total = passed = failed = skipped = 0

for report in sorted(REPORTS.rglob("*.xml")):
    try:
        tree = ET.parse(report)
        cases = list(tree.iter("testcase"))

        if not cases:
            continue

        t = len(cases)
        f = sum(
            c.find("failure") is not None
            or c.find("error") is not None
            for c in cases
        )
        s = sum(c.find("skipped") is not None for c in cases)
        p = t - f - s

        total += t
        passed += p
        failed += f
        skipped += s

        rows.append(
            f"<tr><td>{html.escape(report.parent.name)}</td>"
            f"<td>{t}</td><td>{p}</td>"
            f"<td>{f}</td><td>{s}</td></tr>"
        )

    except ET.ParseError:
        continue

links = []

for file in sorted(REPORTS.rglob("*")):
    if file.is_file():
        path = file.relative_to(ROOT).as_posix()
        links.append(
            f'<a href="{html.escape(path, quote=True)}">'
            f'{html.escape(file.parent.name)} / '
            f'{html.escape(file.name)}</a>'
        )

rate = round(passed / total * 100, 2) if total else 0
updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

page = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GeneScope QA & Security Portal</title>
<style>
* {{ box-sizing: border-box; }}
body {{
    background: #0f172a;
    color: #e2e8f0;
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 30px;
}}
main {{ max-width: 1200px; margin: auto; }}
h1 {{ color: #38bdf8; }}
.cards {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 15px;
}}
.card {{
    background: #1e293b;
    padding: 22px;
    border-radius: 12px;
}}
.number {{
    font-size: 32px;
    font-weight: bold;
    margin-top: 10px;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    background: #1e293b;
}}
td, th {{
    padding: 14px;
    text-align: left;
    border-bottom: 1px solid #334155;
}}
a {{
    display: block;
    color: #7dd3fc;
    padding: 10px;
    overflow-wrap: anywhere;
}}
section {{ margin-top: 35px; }}
</style>
</head>
<body>
<main>
<h1>GeneScope Pipeline</h1>
<h2>Master QA & Security Portal</h2>
<p>Last updated: {updated}</p>

<div class="cards">
<div class="card">Total Tests<div class="number">{total}</div></div>
<div class="card">Passed<div class="number">{passed}</div></div>
<div class="card">Failed<div class="number">{failed}</div></div>
<div class="card">Skipped<div class="number">{skipped}</div></div>
<div class="card">Pass Rate<div class="number">{rate}%</div></div>
</div>

<section>
<h2>Application</h2>
<a href="https://genescope-pipeline-1.onrender.com">
Live GeneScope Website</a>
<a href="https://github.com/kanishka533/genescope-pipeline/releases/download/v2.0.0/app-debug.apk">
Download Android APK</a>
<a href="https://github.com/kanishka533/genescope-pipeline/actions">
GitHub Actions</a>
</section>

<section>
<h2>Automated Test Results</h2>
<table>
<tr>
<th>Suite</th><th>Total</th><th>Passed</th>
<th>Failed</th><th>Skipped</th>
</tr>
{''.join(rows) or '<tr><td colspan="5">No XML results available</td></tr>'}
</table>
<p>Totals include available JUnit XML reports only.</p>
</section>

<section>
<h2>QA, Performance & Security Reports</h2>
{''.join(links) or '<p>No reports available.</p>'}
</section>

</main>
</body>
</html>
"""

(ROOT / "index.html").write_text(page, encoding="utf-8")

print(f"Portal generated: {total} tests, {passed} passed, {failed} failed")