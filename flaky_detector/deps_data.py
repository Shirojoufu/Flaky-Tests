"""Read per-test dependencies from a language-neutral JSON file, for projects without coverage.py.

The file maps each test's JUnit key (``classname.name``) to the files it executed::

    {"tests/unit/stl.test.mjs.test.default, 1 sheet": ["index.html", "tests/unit/stl.test.mjs"]}
"""

from __future__ import annotations

import json
from pathlib import Path, PurePosixPath

from .gitutil import try_git


def load(path: Path, root: Path) -> dict[str, dict]:
    """Entries shaped like ``coverage_data.dependencies_by_test``, with paths relative to ``root``.

    A test that lists no files inside the repository is left out, so it falls back to the whole tree.
    """
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} is not valid JSON: {exc}") from exc
    if not isinstance(raw, dict) or not all(
        isinstance(files, list) and all(isinstance(file, str) for file in files) for files in raw.values()
    ):
        raise ValueError(f"{path} must map each test to a list of file paths")
    tests = {}
    for key, files in raw.items():
        inside = {rel for file in files if (rel := _relative(file, root))}
        if inside:
            tests[key] = {"file": None, "deps": inside}
    return tests


def measurable_files(tests: dict[str, dict], root: Path) -> set[str]:
    """Every listed file, plus tracked files with the same extensions.

    A failing test may load a file it never loads when it passes, such as an error handler. Runs
    where nothing loaded that file must still record its hash to be comparable.
    """
    listed = {file for test in tests.values() for file in test["deps"]}
    extensions = {PurePosixPath(file).suffix for file in listed} - {""}
    tracked = (try_git(["-c", "core.quotePath=false", "ls-files", "-z"], root) or "").split("\0")
    return listed | {file for file in tracked if PurePosixPath(file).suffix in extensions}


def _relative(file: str, root: Path) -> str | None:
    """``file`` as a POSIX path under ``root``, or None if it is outside it (a built-in module, say)."""
    path = Path(file.replace("\\", "/"))
    try:
        return (path if path.is_absolute() else root / path).resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return None
