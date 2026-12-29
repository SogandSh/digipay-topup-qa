"""Write a pytest-only GitHub Actions summary from the JUnit XML file."""

from __future__ import annotations

import logging
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_JUNIT = PROJECT_ROOT / "reports" / "junit.xml"

logger = logging.getLogger(__name__)


def _status(case: ET.Element) -> str:
    if case.find("failure") is not None or case.find("error") is not None:
        return "failed"
    if case.find("skipped") is not None:
        return "skipped"
    return "passed"


def _icon(status: str) -> str:
    if status == "passed":
        return "✅"
    if status == "skipped":
        return "⏭️"
    return "❌"


def _suite_cases(suite: ET.Element) -> list[ET.Element]:
    return list(suite.findall("testcase"))


def build_summary(junit_path: Path) -> str:
    if not junit_path.exists():
        return "# Top-up test results\n\nNo pytest results were found.\n"

    root = ET.parse(junit_path).getroot()
    suites = list(root.findall("testsuite"))
    if root.tag == "testsuite":
        suites = [root]

    lines = ["# Top-up test results", ""]
    total_passed = 0
    total_failed = 0
    total_skipped = 0
    suite_rows: list[str] = []
    detail_blocks: list[str] = []

    for suite in suites:
        suite_name = suite.get("name") or "pytest"
        cases = _suite_cases(suite)
        passed = failed = skipped = 0
        detail = [f"### {suite_name}", "", "```"]
        current_group = ""

        for case in cases:
            status = _status(case)
            if status == "passed":
                passed += 1
            elif status == "skipped":
                skipped += 1
            else:
                failed += 1

            group = case.get("classname") or ""
            if group and group != current_group:
                detail.append(group)
                current_group = group

            detail.append(f"  {_icon(status)} {case.get('name')}")
            error = case.find("failure")
            if error is None:
                error = case.find("error")
            if error is not None:
                message = (error.get("message") or "").strip().splitlines()
                if message:
                    detail.append(f"    {message[0]}")

        detail.append("```")
        total_passed += passed
        total_failed += failed
        total_skipped += skipped
        suite_time = suite.get("time") or "0"
        suite_rows.append(
            f"| {suite_name} | {passed} | {failed} | {skipped} | {suite_time}s |"
        )
        detail_blocks.extend(detail)
        detail_blocks.append("")

    lines.append(
        f"## {total_passed} passed, {total_failed} failed and {total_skipped} skipped"
    )
    lines.extend(
        [
            "",
            "| Test suite | Passed | Failed | Skipped | Time |",
            "|:---|---:|---:|---:|---:|",
            *suite_rows,
            "",
            *detail_blocks,
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    logging.basicConfig(level=logging.INFO)
    junit_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_JUNIT
    summary = build_summary(junit_path)
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        Path(summary_path).write_text(summary, encoding="utf-8")
        logger.info("Wrote pytest summary to GitHub Actions")
    else:
        print(summary, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
