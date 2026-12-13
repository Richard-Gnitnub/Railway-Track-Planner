"""Verify expected regression cases ran and passed in a pytest JUnit report."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

MANIFEST = Path(__file__).with_name("required_regressions.txt")


def required_cases(path: Path) -> frozenset[str]:
    """Read the stable pytest node IDs listed in the regression manifest."""
    cases = [
        text
        for line in path.read_text(encoding="utf-8").splitlines()
        if (text := line.strip()) and not text.startswith("#")
    ]
    if not cases or len(set(cases)) != len(cases):
        raise ValueError("required regression manifest is empty or has duplicate node IDs")
    return frozenset(cases)


def assess_report(report: ElementTree.Element, required: frozenset[str]) -> tuple[int, list[str]]:
    """Detect absent cases, duplicate results, skips and failures."""
    results = Counter()
    issues = []
    for case in report.iter("testcase"):
        module, name = case.get("classname"), case.get("name")
        if not module or not name:
            issues.append("Result has no testcase identity.")
            continue
        node = f"{module.replace('.', '/')}.py::{name}"
        results[node] += 1
        for outcome in ("skipped", "failure", "error"):
            if case.find(outcome) is not None:
                issues.append(f"Test reported {outcome}: {node}")
    issues.extend(f"Missing test: {node}" for node in sorted(required - results.keys()))
    issues.extend(f"Duplicate test result: {node}" for node, count in results.items() if count > 1)
    return sum(results.values()), issues


def main() -> int:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="pytest JUnit XML report")
    arguments = parser.parse_args()
    try:
        report = ElementTree.parse(arguments.report).getroot()
        count, issues = assess_report(report, required_cases(MANIFEST))
    except (ElementTree.ParseError, OSError, ValueError) as error:
        print(f"Could not verify regression evidence. {error}")
        return 1
    if issues:
        print("Regression evidence incomplete.")
        print("\n".join(issues))
        return 1
    print(f"Regression evidence complete. {count} cases.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
