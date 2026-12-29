"""The rolling issue: one per check, in step with the list, ticks kept."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING, Any

import pytest

from scripts.tracking.issue.sync import MAX_BODY, findings, gh_api, main, merge, sync

if TYPE_CHECKING:
    from pathlib import Path

_BOT = "github-actions[bot]"


class _Tracker:
    """A tracker in memory that answers like the GitHub API."""

    def __init__(self, *issues: dict[str, Any]) -> None:
        self.issues = [
            {"title": "T", "state": "open", "user": {"login": _BOT}} | issue
            for issue in issues
        ]
        self.comments: list[str] = []
        self.writes = 0

    def __call__(self, method: str, path: str, payload: Any = None) -> Any:  # noqa: ANN401
        if method == "GET":
            page = int(path.rsplit("=", 1)[1])
            return self.issues[(page - 1) * 100 : page * 100]
        self.writes += 1
        if path.endswith("/comments"):
            self.comments.append(payload["body"])
            return {}
        if method == "POST":
            made = {"number": 99, "state": "open", "user": {"login": _BOT}} | payload
            self.issues.append(made)
            return made
        number = int(path.rsplit("/", 1)[1])
        issue = next(i for i in self.issues if i["number"] == number)
        issue.update(payload)
        return issue


def test_a_first_finding_opens_the_issue() -> None:
    """No issue yet: it is created with the list."""
    tracker = _Tracker()

    assert sync("o/r", "T", "- a\n", tracker) == "opened #99: 1 findings"
    assert tracker.issues[0]["body"] == "- a\n"


@pytest.mark.parametrize("body", ["", "- [x] a\n"])
def test_nothing_to_do_opens_nothing(body: str) -> None:
    """An empty or wholly ticked list writes nothing."""
    tracker = _Tracker()

    assert sync("o/r", "T", body, tracker) == "nothing to report"
    assert tracker.writes == 0


def test_the_same_list_writes_nothing() -> None:
    """A second run of the same week changes nothing."""
    tracker = _Tracker({"number": 1, "body": "- a"})

    assert sync("o/r", "T", "- a\n", tracker) == "#1 is up to date"
    assert tracker.writes == 0


def test_a_new_finding_updates_the_text_and_is_told_in_a_comment() -> None:
    """Only what was not there before is in the comment."""
    tracker = _Tracker({"number": 1, "body": "- a\n"})

    assert sync("o/r", "T", "- a\n- b\n", tracker) == "updated #1: 2 findings, 1 new"
    assert tracker.issues[0]["body"] == "- a\n- b\n"
    assert tracker.comments == ["New:\n\n- b\n"]


def test_a_finding_gone_updates_without_a_comment() -> None:
    """A shorter list is no news."""
    tracker = _Tracker({"number": 1, "body": "- a\n- b\n"})

    sync("o/r", "T", "- a\n", tracker)

    assert tracker.issues[0]["body"] == "- a\n"
    assert tracker.comments == []


def test_an_empty_list_closes_the_issue_once() -> None:
    """The issue closes; the next empty run leaves it closed."""
    tracker = _Tracker({"number": 1, "body": "- a\n"})

    assert sync("o/r", "T", "", tracker) == "closed #1"
    assert tracker.issues[0]["state"] == "closed"
    assert sync("o/r", "T", "", tracker) == "nothing to report"


def test_a_tick_survives_the_next_run_and_an_older_issue() -> None:
    """Ticked in the open issue or in a closed one: ticked for good."""
    tracker = _Tracker(
        {"number": 1, "state": "closed", "body": "- [x] a\n"},
        {"number": 2, "body": "- [X] b\n- [ ] c\n"},
    )

    sync("o/r", "T", "- [ ] a\n- [ ] b\n- [ ] c\n- [ ] d\n", tracker)

    assert tracker.issues[1]["body"] == "- [x] a\n- [x] b\n- [ ] c\n- [ ] d\n"
    assert tracker.comments == ["New:\n\n- d\n"]


def test_every_finding_ticked_closes_and_a_new_one_reopens() -> None:
    """The issue is open exactly while something is not ticked."""
    tracker = _Tracker({"number": 1, "body": "- [x] a\n"})

    assert sync("o/r", "T", "- [ ] a\n", tracker) == "closed #1"
    sync("o/r", "T", "- [ ] a\n- [ ] b\n", tracker)

    assert tracker.issues[0]["state"] == "open"
    assert tracker.issues[0]["body"] == "- [x] a\n- [ ] b\n"


def test_the_issues_of_others_and_pull_requests_are_left_alone() -> None:
    """The same title by a person, or on a pull request, is not ours."""
    tracker = _Tracker(
        {"number": 1, "body": "- a\n", "user": {"login": "someone"}},
        {"number": 2, "body": "- a\n", "pull_request": {}},
        {"number": 3, "body": "- a\n", "title": "Other"},
    )

    assert sync("o/r", "T", "- a\n", tracker) == "opened #99: 1 findings"


def test_the_issue_is_found_past_the_first_page() -> None:
    """A hundred other issues do not hide it."""
    others = [{"number": n, "body": "", "title": "Other"} for n in range(200, 100, -1)]
    tracker = _Tracker(*others, {"number": 1, "body": None})

    assert sync("o/r", "T", "- a\n", tracker) == "updated #1: 1 findings, 1 new"


def test_a_list_too_long_for_github_is_cut_at_a_line() -> None:
    """GitHub refuses a text over 65,536 characters."""
    text = merge("\n".join(f"- finding {n}" for n in range(9000)), set())

    assert len(text) < MAX_BODY + 100
    assert "see the log of the workflow" in text
    assert all(line.startswith("finding ") for line in findings(text))


def test_main_reads_the_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The command takes the repository from the workflow."""
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    body = tmp_path / "list.md"
    body.write_text("- a\n", encoding="utf-8")

    assert main(["--title", "T", "--body-file", str(body)], _Tracker()) == 0
    assert "opened #99" in capsys.readouterr().out


def test_a_refused_call_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    """A failure of ``gh`` turns the job red with its reason."""

    class _Refused:
        returncode = 1
        stdout = ""
        stderr = "HTTP 403"

    monkeypatch.setattr(subprocess, "run", lambda *_, **__: _Refused())

    with pytest.raises(RuntimeError, match="HTTP 403"):
        gh_api("GET", "x")
