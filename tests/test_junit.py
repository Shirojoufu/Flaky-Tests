from flaky_detector.junit import ERROR, FAILED, PASSED, SKIPPED, merge_suites, parse_junit

REPORT = """<?xml version="1.0" encoding="utf-8"?>
<testsuites><testsuite name="pytest" tests="5">
  <testcase classname="tests.test_app" name="test_ok" time="0.010"/>
  <testcase classname="tests.test_app" name="test_bad" time="0.020">
    <failure message="AssertionError: 1 != 2">trace</failure>
  </testcase>
  <testcase classname="tests.test_app.TestThing" name="test_param[a|b]" time="0.001">
    <skipped message="not today"/>
  </testcase>
  <testcase classname="tests.test_app" name="test_teardown" time="0.5"/>
  <testcase classname="tests.test_app" name="test_teardown" time="0.1">
    <error message="teardown blew up"/>
  </testcase>
</testsuite></testsuites>
"""


def test_parses_outcomes_and_keys(tmp_path):
    path = tmp_path / "junit.xml"
    path.write_text(REPORT, encoding="utf-8")

    results = parse_junit(path)

    assert {k: r.outcome for k, r in results.items()} == {
        "tests.test_app.test_ok": PASSED,
        "tests.test_app.test_bad": FAILED,
        "tests.test_app.TestThing.test_param[a|b]": SKIPPED,
        "tests.test_app.test_teardown": ERROR,
    }
    assert results["tests.test_app.test_bad"].message == "AssertionError: 1 != 2"


def test_duplicate_entries_keep_worst_outcome_and_total_time(tmp_path):
    path = tmp_path / "junit.xml"
    path.write_text(REPORT, encoding="utf-8")

    teardown = parse_junit(path)["tests.test_app.test_teardown"]

    assert teardown.outcome == ERROR
    assert teardown.duration == 0.6


def suite(path, *cases):
    """Write a report with one testcase per ``(name, passed)``."""
    body = "".join(
        f'<testcase classname="app" name="{name}">{"" if ok else "<failure/>"}</testcase>' for name, ok in cases
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"<testsuite>{body}</testsuite>", encoding="utf-8")
    return path


def outcomes(attempts):
    return {key: [r.outcome for r in results] for key, results in attempts.items()}


def test_suites_merge_and_only_shared_names_are_prefixed(tmp_path):
    unit = suite(tmp_path / "unit.xml", ("loads", True), ("parses", False))
    browser = suite(tmp_path / "browser.xml", ("loads", False), ("draws", True))
    retries = [
        suite(tmp_path / "unit-retry-1.xml", ("parses", True)),
        suite(tmp_path / "browser-retry-1.xml", ("loads", True)),
    ]

    attempts, warnings = merge_suites([unit, browser], retries)

    assert outcomes(attempts) == {
        "unit:app.loads": [PASSED],
        "app.parses": [FAILED, PASSED],
        "browser:app.loads": [FAILED, PASSED],
        "app.draws": [PASSED],
    }
    assert warnings == []


def test_same_file_name_in_different_directories(tmp_path):
    a = suite(tmp_path / "a" / "junit.xml", ("loads", False))
    b = suite(tmp_path / "b" / "junit.xml", ("loads", True))
    retry = suite(tmp_path / "a" / "junit-retry-1.xml", ("loads", True))

    attempts, _ = merge_suites([a, b], [retry])

    assert sorted(outcomes(attempts).values()) == [[FAILED, PASSED], [PASSED]]


def test_retry_that_fits_no_suite_is_ignored_with_a_warning(tmp_path):
    suites = [suite(tmp_path / f"{name}.xml", ("loads", False)) for name in ("unit", "browser")]

    attempts, [warning] = merge_suites(suites, [suite(tmp_path / "again.xml", ("loads", True))])

    assert list(outcomes(attempts).values()) == [[FAILED], [FAILED]]
    assert "app.loads" in warning


def test_one_suite_keeps_its_keys_whatever_the_retry_is_called(tmp_path):
    junit = suite(tmp_path / "junit.xml", ("loads", False))

    attempts, _ = merge_suites([junit], [suite(tmp_path / "again.xml", ("loads", True))])

    assert outcomes(attempts) == {"app.loads": [FAILED, PASSED]}
