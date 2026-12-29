"""Keep one GitHub issue in step with the list a scheduled check prints.

A red job every week is soon ignored, and an issue for each finding floods
the tracker.  Each check keeps a single issue instead: its text is the list
of today, a comment names what is new, and it closes when the list is empty.

The list is Markdown: one finding a line, starting with ``- ``.  A finding
that starts with ``- [ ] `` can be dismissed: tick it in the issue and it
stays ticked, in the issues closed before too.  The issue is open while a
finding is not ticked.

Only the issues the workflow opened are read or changed: an issue of
somebody else with the same title is left alone.

Usage, in a workflow with ``issues: write``::

    python scripts/tracking/issue/sync.py --title "Deadlines" --body-file list.md

``GH_TOKEN`` and ``GITHUB_REPOSITORY`` come from the workflow.  The script
uses the standard library and the ``gh`` command.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess  # noqa: S404
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

__all__ = ["findings", "gh_api", "main", "merge", "sync"]

#: The account GitHub Actions opens issues with.
AUTHOR: Final = "github-actions[bot]"
#: The longest text GitHub takes for an issue, with some room.
MAX_BODY: Final = 60_000
_OPEN: Final = "- [ ] "
_DONE: Final = "- [x] "

Json = dict[str, Any]
#: Calls the GitHub API: method, path, payload; returns the parsed answer.
Api = Callable[[str, str, Json | None], Any]


def gh_api(method: str, path: str, payload: Json | None = None) -> Any:  # noqa: ANN401
    """Call the GitHub API with the ``gh`` command.

    Returns:
        The parsed answer.

    Raises:
        RuntimeError: If GitHub refuses the call.
    """
    command = ["gh", "api", "--method", method, path]
    if payload is not None:
        command += ["--input", "-"]
    done = subprocess.run(  # noqa: S603
        command,
        input=None if payload is None else json.dumps(payload),
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode:
        msg = f"gh api {method} {path}: {done.stderr.strip()}"
        raise RuntimeError(msg)
    return json.loads(done.stdout)


def _plain(line: str) -> str:
    """Drop the tick box of a finding.

    Returns:
        The text, the same ticked or not.
    """
    for mark in (_OPEN, _DONE, "- [X] "):
        if line.startswith(mark):
            return line.removeprefix(mark)
    return line.removeprefix("- ")


def findings(body: str) -> dict[str, bool]:
    """Return the findings of a text, each with whether it is ticked.

    Returns:
        ``{finding: ticked}``, in order.
    """
    lines = [line.rstrip() for line in body.splitlines()]
    return {
        _plain(line): line.lower().startswith(_DONE)
        for line in lines
        if line.startswith("- ")
    }


def merge(body: str, ticked: set[str]) -> str:
    """Tick again in ``body`` the findings already dismissed.

    Returns:
        The text, cut at a whole line when GitHub would refuse its length.
    """
    lines = [
        _DONE + _plain(line)
        if line.startswith(_OPEN) and _plain(line.rstrip()) in ticked
        else line
        for line in body.strip().splitlines()
    ]
    text = "\n".join(lines) + "\n"
    if len(text) <= MAX_BODY:
        return text
    cut = text[:MAX_BODY].rsplit("\n", 1)[0]
    return f"{cut}\n\nThe list is longer: see the log of the workflow.\n"


def _own_issues(repo: str, title: str, api: Api) -> list[Json]:
    """Read the issues the workflow opened with this title.

    Returns:
        The issues, newest first.
    """
    found: list[Json] = []
    page = 1
    while True:
        path = (
            f"repos/{repo}/issues?state=all&creator=github-actions%5Bbot%5D"
            f"&per_page=100&page={page}"
        )
        batch = api("GET", path, None)
        found += [
            issue
            for issue in batch
            if issue["title"] == title
            and issue["user"]["login"] == AUTHOR
            and "pull_request" not in issue
        ]
        if len(batch) < 100:
            return sorted(found, key=lambda issue: -issue["number"])
        page += 1


def sync(repo: str, title: str, body: str, api: Api = gh_api) -> str:
    """Create, update, reopen or close the issue ``title`` from ``body``.

    Returns:
        What was done, for the log.
    """
    issues = _own_issues(repo, title, api)
    known = [findings(issue["body"] or "") for issue in issues]
    ticked = {line for old in known for line, done in old.items() if done}
    text = merge(body, ticked)
    now = findings(text)
    pending = [line for line, done in now.items() if not done]

    if not issues:
        if not pending:
            return "nothing to report"
        made = api("POST", f"repos/{repo}/issues", {"title": title, "body": text})
        return f"opened #{made['number']}: {len(pending)} findings"

    issue = issues[0]
    path = f"repos/{repo}/issues/{issue['number']}"
    if not pending:
        if issue["state"] == "closed":
            return "nothing to report"
        note = "Nothing left to do: closed by the scheduled check."
        api("POST", f"{path}/comments", {"body": note})
        api("PATCH", path, {"state": "closed"})
        return f"closed #{issue['number']}"

    fresh = [line for line in pending if line not in known[0]]
    if issue["state"] == "open" and text.strip() == (issue["body"] or "").strip():
        return f"#{issue['number']} is up to date"
    api("PATCH", path, {"body": text, "state": "open"})
    if fresh:
        listed = merge("New:\n\n" + "\n".join(f"- {line}" for line in fresh), set())
        api("POST", f"{path}/comments", {"body": listed})
    return f"updated #{issue['number']}: {len(pending)} findings, {len(fresh)} new"


def main(argv: list[str] | None = None, api: Api = gh_api) -> int:
    """Sync one issue with the list in a file.

    Returns:
        0; a failed call to GitHub raises.
    """
    parser = argparse.ArgumentParser(description="Keep one issue in step with a list.")
    parser.add_argument("--title", required=True)
    parser.add_argument("--body-file", type=Path, required=True)
    args = parser.parse_args(argv)
    body = args.body_file.read_text(encoding="utf-8")
    print(sync(os.environ["GITHUB_REPOSITORY"], args.title, body, api))
    return 0


if __name__ == "__main__":
    sys.exit(main())
