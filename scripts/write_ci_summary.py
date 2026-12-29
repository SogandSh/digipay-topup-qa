"""Write a GitHub Actions summary of passed and failed tests."""

from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_JUNIT = PROJECT_ROOT / "reports" / "junit.xml"


def _cases(root: ET.Element) -> list[ET.Element]:
    return list(root.iter("testcase"))


def _status(case: ET.Element) -> str:
    if case.find("failure") is not None or case.find("error") is not None:
        return "failed"
    if case.find("skipped") is not None:
        return "skipped"
    return "passed"


def build_summary(junit_path: Path) -> str:
    if not junit_path.exists():
        return (
            "## Top-up test results\n\n"
            "JUnit report was not found. The test step may have failed before pytest finished.\n"
        )

    root = ET.parse(junit_path).getroot()
    cases = _cases(root)
    failed = [case for case in cases if _status(case) == "failed"]
    skipped = [case for case in cases if _status(case) == "skipped"]
    passed = [case for case in cases if _status(case) == "passed"]

    lines = [
        "## Top-up test results",
        "",
        f"- Total: **{len(cases)}**",
        f"- Passed: **{len(passed)}**",
        f"- Failed: **{len(failed)}**",
        f"- Skipped: **{len(skipped)}**",
        "",
    ]

    if failed:
        lines.extend(["### Failed tests", ""])
        for case in failed:
            lines.append(f"- `{case.get('name', 'unknown')}`")
        lines.append("")

    lines.extend(["### All tests", "", "| Result | Test |", "| --- | --- |"])
    for case in cases:
        mark = {"passed": "PASS", "failed": "FAIL", "skipped": "SKIP"}[_status(case)]
        lines.append(f"| {mark} | `{case.get('name', 'unknown')}` |")

    lines.extend(
        [
            "",
            "Download `pytest-html-report` from Artifacts, unzip it, then open `report.html`.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    junit_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_JUNIT
    summary = build_summary(junit_path)
    summary_file = os.getenv("GITHUB_STEP_SUMMARY")
    if summary_file:
        with Path(summary_file).open("a", encoding="utf-8") as handle:
            handle.write(summary)
    else:
        print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
