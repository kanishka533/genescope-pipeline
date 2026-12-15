from pathlib import Path
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path("portal/reports/latest")
OUTPUT = Path("portal/reports/excel")
OUTPUT.mkdir(parents=True, exist_ok=True)

SUITES = {
    "Selenium": "selenium-results.xml",
    "Backend_API": "api-results.xml",
    "Appium": "mobile-results.xml",
}

HEADERS = [
    "Test ID", "Module", "Test Case",
    "Expected Result", "Actual Result",
    "Status", "Duration (s)", "Error Details"
]


def format_sheet(ws):
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor="17365D")
        cell.font = Font(bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center")

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(
                vertical="top", wrap_text=True
            )

            if cell.value == "PASS":
                cell.fill = PatternFill(
                    "solid", fgColor="C6EFCE"
                )
            elif cell.value in ("FAIL", "ERROR"):
                cell.fill = PatternFill(
                    "solid", fgColor="FFC7CE"
                )
            elif cell.value == "SKIP":
                cell.fill = PatternFill(
                    "solid", fgColor="FFEB9C"
                )

    for column in ws.columns:
        width = max(
            len(str(c.value or "")) for c in column
        )
        ws.column_dimensions[
            get_column_letter(column[0].column)
        ].width = min(max(width + 4, 15), 65)


summary = Workbook()
overview = summary.active
overview.title = "QA Summary"

overview.append([
    "Test Suite", "Total", "Passed",
    "Failed", "Errors", "Skipped", "Pass Rate"
])

combined = summary.create_sheet("All Test Cases")
combined.append(["Suite"] + HEADERS)

for suite, filename in SUITES.items():

    reports = sorted(ROOT.rglob(filename))

    if not reports:
        print(f"Missing report: {filename}")
        overview.append([
            suite, None, None, None,
            None, None, "Not available"
        ])
        continue

    wb = Workbook()
    ws = wb.active
    ws.title = "Test Execution"
    ws.append(HEADERS)

    counts = {
        "PASS": 0,
        "FAIL": 0,
        "ERROR": 0,
        "SKIP": 0
    }

    cases = list(ET.parse(reports[0]).iter("testcase"))

    for i, case in enumerate(cases, 1):
        status = "PASS"
        details = ""

        for tag, result in [
            ("failure", "FAIL"),
            ("error", "ERROR"),
            ("skipped", "SKIP")
        ]:
            element = case.find(tag)

            if element is not None:
                status = result
                details = element.get("message", "")
                break

        counts[status] += 1

        row = [
            f"{suite.upper()}-{i:03d}",
            case.get("classname", ""),
            case.get("name", ""),
            "Test assertions satisfied",
            status,
            status,
            float(case.get("time", 0)),
            details[:2000]
        ]

        ws.append(row)
        combined.append([suite] + row)

    total = len(cases)
    rate = counts["PASS"] / total if total else 0

    overview.append([
        suite,
        total,
        counts["PASS"],
        counts["FAIL"],
        counts["ERROR"],
        counts["SKIP"],
        rate
    ])

    overview.cell(
        overview.max_row, 7
    ).number_format = "0.00%"

    format_sheet(ws)

    wb.save(OUTPUT / f"{suite}_Test_Report.xlsx")

    print(f"{suite}: {total} tests")

overview.append([
    "TOTAL",
    "=SUM(B2:B4)",
    "=SUM(C2:C4)",
    "=SUM(D2:D4)",
    "=SUM(E2:E4)",
    "=SUM(F2:F4)",
    "=IFERROR(C5/B5,0)"
])

overview["G5"].number_format = "0.00%"

metadata = summary.create_sheet("Report Information")
metadata.append(["Property", "Value"])
metadata.append([
    "Generated UTC",
    datetime.now(timezone.utc).isoformat()
])
metadata.append(["Project", "GeneScope Pipeline"])
metadata.append(["Source", "Executed JUnit XML reports"])
metadata.append([
    "Scope",
    "Selenium, Backend API and Appium"
])

for sheet in summary.worksheets:
    format_sheet(sheet)

summary.save(OUTPUT / "Master_QA_Report.xlsx")

print("Excel reports generated successfully.")