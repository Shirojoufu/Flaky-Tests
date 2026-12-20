# Flaky test report

**Runs analysed:** 13 (12 on main, 1 from pull requests) · **Tests tracked:** 47 · **Flaky:** 0 (🔴 0 critical, 🟠 0 high, 🟡 0 medium, ⚪ 0 low) · **Consistently failing:** 0 · **Fixed flakes:** 0

## This run

main (merge of #4) · commit `b64aa2d` · Merge pull request #4 from Shirojoufu/non-python-projects

All 47 tests passed.

## Flaky tests

No flaky tests detected: no test has both passed and failed on the same code.

## Trends

```mermaid
xychart-beta
    title "First-attempt pass rate (%), last 13 runs"
    x-axis "Run" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    y-axis "Pass rate" 0 --> 100
    line [96.15, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0]
```

```mermaid
xychart-beta
    title "Flaky failures per run, last 13 runs"
    x-axis "Run" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    y-axis "Flaky failures" 0 --> 1
    bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

```mermaid
xychart-beta
    title "Line coverage (%), last 13 runs"
    x-axis "Run" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    y-axis "Coverage" 0 --> 100
    line [88.65, 92.11, 92.13, 92.54, 92.26, 92.26, 92.3, 92.0, 91.96, 91.96, 91.96, 92.89, 92.89]
```

<details><summary>Run key</summary>

| Run | Commit | Where | Date |
| --- | --- | --- | --- |
| 1 | `c9eafd7` | main | 2026-10-22 |
| 2 | `c120253` | main | 2026-10-22 |
| 3 | `fa52739` | main | 2026-10-22 |
| 4 | `37ca78a` | main | 2026-10-22 |
| 5 | `fcbe75a` | main | 2026-10-22 |
| 6 | `4c1f6f0` | main | 2026-10-22 |
| 7 | `4d866f2` | main | 2026-10-22 |
| 8 | `d873311` | main | 2026-10-22 |
| 9 | `ec75748` | main | 2026-10-22 |
| 10 | `ec75748` | main (workflow_dispatch) | 2026-10-22 |
| 11 | `8016ecd` | main | 2026-10-22 |
| 12 | `6c8ccbd` | PR #4 | 2026-12-20 |
| 13 | `b64aa2d` | main (merge of #4) | 2026-12-20 |

</details>

## Coverage

**Total:** 92.89% of 1097 statements (+0.93 vs main at `8016ecd`) · **This change:** 97.8% of 91 changed statements covered

### Untested lines in this change

| File | Uncovered changed lines |
| --- | --- |
| `flaky_detector/cli.py` | 121-122 |

### Files no test executes

- `flaky_detector/__main__.py`

### Files below 80% coverage

| File | Coverage | Missing lines |
| --- | --- | --- |
| `flaky_detector/__main__.py` | 0.0% | 1, 3 |

## Graph data

- `runs.csv`: one row per run: pass rate, failures, flaky failures, coverage, diff coverage
- `runs.json`: same as runs.csv, as JSON
- `test_outcomes.csv`: every test attempt in every run (long format, for heatmaps)
- `flaky_tests.json`: flaky and failing tests with stats, onset and per-run timeline
- `coverage_files.csv`: per-file coverage for the latest run with coverage
- `coverage_gaps.json`: files below threshold, never-executed files, uncovered changed lines
