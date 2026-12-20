import json

import pytest

from flaky_detector import deps_data
from flaky_detector.analysis import fingerprints
from flaky_detector.cli import main
from flaky_detector.gitutil import run_git
from flaky_detector.store import load_runs

SUITE = '<testsuite><testcase classname="unit" name="adds"/></testsuite>'


@pytest.fixture
def repo(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    repo.mkdir()
    run_git(["init", "-q"], repo)
    for name in ("add.mjs", "errors.mjs", "other.mjs", "README.md"):
        (repo / name).write_text(name, encoding="utf-8")
    commit(repo)
    for name in ("GITHUB_EVENT_PATH", "GITHUB_SHA"):
        monkeypatch.delenv(name, raising=False)
    return repo


def commit(repo):
    run_git(["add", "-A"], repo)
    run_git(["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "c"], repo)


def ingest(repo, tmp_path, monkeypatch, run_id, deps):
    monkeypatch.setenv("GITHUB_RUN_ID", run_id)
    (tmp_path / "unit.xml").write_text(SUITE, encoding="utf-8")
    (tmp_path / "deps.json").write_text(json.dumps(deps), encoding="utf-8")
    return main(["ingest", "--junit", str(tmp_path / "unit.xml"), "--deps", str(tmp_path / "deps.json"),
                 "--store", str(tmp_path / "runs"), "--root", str(repo)])


def test_unrelated_changes_keep_the_fingerprint_and_related_ones_change_it(repo, tmp_path, monkeypatch):
    deps = {"unit.adds": ["add.mjs"]}
    assert ingest(repo, tmp_path, monkeypatch, "1", deps) == 0
    (repo / "other.mjs").write_text("changed", encoding="utf-8")
    commit(repo)
    assert ingest(repo, tmp_path, monkeypatch, "2", deps) == 0
    (repo / "add.mjs").write_text("changed", encoding="utf-8")
    commit(repo)
    assert ingest(repo, tmp_path, monkeypatch, "3", deps) == 0

    runs = load_runs(tmp_path / "runs")
    by_run = fingerprints(runs)
    prints = [by_run[(i, "unit.adds")] for i in range(3)]
    assert runs[0]["tests"]["unit.adds"]["fingerprint_kind"] == "precise"
    assert prints[0] == prints[1] != prints[2]


def test_a_file_only_one_run_loaded_does_not_look_like_a_code_change(repo, tmp_path, monkeypatch):
    ingest(repo, tmp_path, monkeypatch, "1", {"unit.adds": ["add.mjs"]})
    ingest(repo, tmp_path, monkeypatch, "2", {"unit.adds": ["add.mjs", "errors.mjs"]})

    by_run = fingerprints(load_runs(tmp_path / "runs"))

    assert by_run[(0, "unit.adds")] == by_run[(1, "unit.adds")]


def test_unlisted_tests_fall_back_to_the_tree(repo, tmp_path, monkeypatch, capsys):
    assert ingest(repo, tmp_path, monkeypatch, "1", {"typo": ["add.mjs"]}) == 0

    [run] = load_runs(tmp_path / "runs")
    assert run["tests"]["unit.adds"]["fingerprint_kind"] == "tree"
    assert "no test in" in capsys.readouterr().err


def test_paths_are_made_relative_and_outside_files_dropped(repo, tmp_path):
    path = tmp_path / "deps.json"
    path.write_text(json.dumps({"a": [str(repo / "add.mjs"), "./other.mjs", "/usr/lib/x.js"], "b": ["/usr/lib/x.js"]}))

    assert deps_data.load(path, repo) == {"a": {"file": None, "deps": {"add.mjs", "other.mjs"}}}


@pytest.mark.parametrize("bad", ["[]", '{"a": "add.mjs"}', "{"])
def test_malformed_file_is_an_error(repo, tmp_path, capsys, bad):
    (tmp_path / "unit.xml").write_text(SUITE, encoding="utf-8")
    (tmp_path / "bad.json").write_text(bad, encoding="utf-8")

    assert main(["ingest", "--junit", str(tmp_path / "unit.xml"), "--deps", str(tmp_path / "bad.json"),
                 "--store", str(tmp_path / "runs"), "--root", str(repo)]) == 2
    assert "bad.json" in capsys.readouterr().err
