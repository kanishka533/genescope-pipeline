import os
import json
import requests
from pathlib import Path
from datetime import datetime, timezone

BASE_URL = os.getenv(
    "BASE_URL",
    "https://genescope-pipeline-1.onrender.com"
)

API_URL = os.getenv(
    "API_URL",
    "https://genescope-pipeline.onrender.com"
)

results = []


def record(test, passed, severity, details):
    result = {
        "test": test,
        "status": "PASS" if passed else "FAIL",
        "severity": severity,
        "details": details
    }

    results.append(result)
    print(f"{result['status']} | {test} | {details}")


def scan_headers(url, label):
    response = requests.get(url, timeout=180)

    record(
        f"{label}: Availability",
        response.status_code == 200,
        "High",
        f"HTTP {response.status_code}"
    )

    record(
        f"{label}: HTTPS",
        response.url.startswith("https://"),
        "High",
        response.url
    )

    headers = {
        "Strict-Transport-Security": "Medium",
        "Content-Security-Policy": "Medium",
        "X-Content-Type-Options": "Low",
        "X-Frame-Options": "Medium",
        "Referrer-Policy": "Low",
        "Permissions-Policy": "Low"
    }

    for header, severity in headers.items():
        record(
            f"{label}: {header}",
            header in response.headers,
            severity,
            response.headers.get(header, "Header missing")
        )

    record(
        f"{label}: Technology disclosure",
        "X-Powered-By" not in response.headers,
        "Low",
        response.headers.get(
            "X-Powered-By", "Not disclosed"
        )
    )


def scan_authorization():
    for endpoint in ["/profile", "/history"]:
        response = requests.get(
            API_URL + endpoint,
            timeout=180
        )

        record(
            f"Unauthorized access: {endpoint}",
            response.status_code == 401,
            "Critical",
            f"HTTP {response.status_code}"
        )

        response = requests.get(
            API_URL + endpoint,
            headers={"Authorization": "Bearer invalid"},
            timeout=180
        )

        record(
            f"Invalid JWT: {endpoint}",
            response.status_code in [401, 422],
            "Critical",
            f"HTTP {response.status_code}"
        )


def main():
    scan_headers(BASE_URL, "Frontend")
    scan_headers(API_URL, "Backend")
    scan_authorization()

    passed = sum(r["status"] == "PASS" for r in results)
    failed = len(results) - passed

    critical = sum(
        r["status"] == "FAIL"
        and r["severity"] == "Critical"
        for r in results
    )

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "critical_failures": critical,
        "results": results
    }

    output = Path("qa/reports")
    output.mkdir(parents=True, exist_ok=True)

    (output / "passive-security.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    lines = [
        "# GeneScope Passive Security Report",
        "",
        f"- Total checks: {len(results)}",
        f"- Passed: {passed}",
        f"- Failed: {failed}",
        f"- Critical failures: {critical}",
        "",
        "| Check | Status | Severity | Details |",
        "|---|---|---|---|"
    ]

    for r in results:
        lines.append(
            f"| {r['test']} | {r['status']} | "
            f"{r['severity']} | {r['details']} |"
        )

    (output / "passive-security.md").write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print(f"\nTotal: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Critical failures: {critical}")

    if critical:
        raise SystemExit(1)


if __name__ == "__main__":
    main()