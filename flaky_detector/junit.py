"""Parse JUnit XML test reports into per-test outcomes."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

PASSED = "passed"
FAILED = "failed"
ERROR = "error"
SKIPPED = "skipped"
FAILURES = frozenset({FAILED, ERROR})

# When a test appears more than once in a report (e.g. a teardown error), the worst outcome wins.
_RANK = {SKIPPED: 0, PASSED: 1, FAILED: 2, ERROR: 3}
MESSAGE_LIMIT = 500


@dataclass
class CaseResult:
    key: str
    outcome: str
    duration: float
    message: str = ""


def case_key(classname: str, name: str) -> str:
    """Identify a test the way pytest's JUnit report does: ``classname.name``."""
    return f"{classname}.{name}" if classname else name


def parse_junit(path: Path) -> dict[str, CaseResult]:
    root = ET.parse(path).getroot()
    results: dict[str, CaseResult] = {}
    for case in root.iter("testcase"):
        key = case_key(case.get("classname", ""), case.get("name", ""))
        outcome, message = _outcome(case)
        try:
            duration = float(case.get("time") or 0)
        except ValueError:
            duration = 0.0
        result = CaseResult(key, outcome, duration, message[:MESSAGE_LIMIT])
        previous = results.get(key)
        if previous is None:
            results[key] = result
        elif _RANK[outcome] > _RANK[previous.outcome]:
            result.duration += previous.duration
            results[key] = result
    return results


def _outcome(case: ET.Element) -> tuple[str, str]:
    for tag, outcome in (("error", ERROR), ("failure", FAILED), ("skipped", SKIPPED)):
        element = case.find(tag)
        if element is not None:
            return outcome, (element.get("message") or element.text or "").strip()
    return PASSED, ""


def merge_suites(junit: list[Path], reruns: list[Path]) -> tuple[dict[str, list[CaseResult]], list[str]]:
    """Every test's attempts over several suites' reports and their retries, plus any warnings.

    Keys stay as they are unless two suites share one. Those tests are prefixed with their
    suite's label, and their retries are matched to a suite by file name.
    """
    suites = {path: parse_junit(path) for path in junit}
    seen = Counter(key for results in suites.values() for key in results)
    labels = _labels(junit)
    attempts: dict[str, list[CaseResult]] = {}
    for path, results in suites.items():
        for key, result in results.items():
            attempts[f"{labels[path]}:{key}" if seen[key] > 1 else key] = [result]

    warnings = []
    for path in reruns:
        suite = _suite_of(path, junit)
        for key, result in parse_junit(path).items():
            if seen[key] > 1:
                if suite is None or key not in suites[suite]:
                    warnings.append(f"can't tell which suite the retry of {key} in {path} belongs to; ignoring it")
                    continue
                key = f"{labels[suite]}:{key}"
            attempts.setdefault(key, []).append(result)
    return attempts, warnings


def _labels(paths: list[Path]) -> dict[Path, str]:
    """A short unique name per file: its stem, or its whole path when stems repeat."""
    stems = Counter(path.stem for path in paths)
    return {path: path.stem if stems[path.stem] == 1 else path.with_suffix("").as_posix() for path in paths}


def _suite_of(rerun: Path, suites: list[Path]) -> Path | None:
    """The suite a retry file belongs to: ``unit-retry-1.xml`` is a retry of ``unit.xml``.

    Files in the same directory win when the name fits several; None if that still leaves a choice.
    """
    fits = [path for path in suites if rerun.stem.startswith(path.stem)]
    longest = max((len(path.stem) for path in fits), default=0)
    fits = [path for path in fits if len(path.stem) == longest]
    if len(fits) > 1:
        fits = [path for path in fits if path.parent == rerun.parent]
    return fits[0] if len(fits) == 1 else None
