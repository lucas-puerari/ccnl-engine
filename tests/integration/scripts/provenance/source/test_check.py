"""The source check: each URL fetched once, its hash compared, nothing written."""

from __future__ import annotations

import json
import urllib.request
from email.message import Message
from io import BytesIO
from typing import TYPE_CHECKING
from urllib.error import HTTPError

import pytest

from scripts.provenance.source.check import (
    Result,
    check,
    fetch,
    fetch_robots,
    render,
    sources,
)

if TYPE_CHECKING:
    from pathlib import Path

_DOC = {"url": "https://example.org/a.pdf", "sha256": "aa"}


def _open(_site: str) -> str:
    return ""


def _bundle(root: Path) -> Path:
    (root / "agreement").mkdir()
    payload = {"meta": {"sources": [_DOC]}, "levels": [{"source": _DOC | {"page": 3}}]}
    (root / "agreement" / "x.json").write_text(json.dumps(payload), encoding="utf-8")
    other = {
        "sources": [{"url": "https://example.org/b.htm", "sha256": "bb"}, {"url": 1}]
    }
    (root / "y.json").write_text(json.dumps(other), encoding="utf-8")
    return root


def test_each_url_is_collected_once_with_its_hashes_and_files(tmp_path: Path) -> None:
    """Nested source objects of every file are found and deduplicated."""
    assert sources(_bundle(tmp_path)) == {
        "https://example.org/a.pdf": ({"aa"}, {"agreement/x.json"}),
        "https://example.org/b.htm": ({"bb"}, {"y.json"}),
    }


def test_each_source_is_ok_changed_or_unreachable(tmp_path: Path) -> None:
    """The hash on record decides; a failed request is unreachable."""

    def get(url: str) -> str:
        if url.endswith(".htm"):
            raise OSError
        return "aa"

    results = check(_bundle(tmp_path), get, _open, pause=0)

    assert [r.status for r in results] == ["ok", "unreachable"]
    assert results[1].error == "OSError"
    changed = Result("u", frozenset({"aa"}), frozenset({"f.json"}), actual="cc")
    assert changed.status == "changed"


def test_the_report_lists_what_is_not_ok() -> None:
    """Counts first, then one row per changed or unreachable URL."""
    results = [
        Result("https://a", frozenset({"aa"}), frozenset({"x.json"}), actual="aa"),
        Result("https://b", frozenset({"bb"}), frozenset({"y.json"}), actual="cc"),
        Result("https://c", frozenset({"dd"}), frozenset({"z.json"}), error="timeout"),
    ]

    page = render(results)

    assert "3 URLs: 1 ok, 1 changed, 1 unreachable, 0 closed" in page
    assert "| changed | https://b | cc | `y.json` |" in page
    assert "| unreachable | https://c | timeout | `z.json` |" in page
    assert "https://a" not in page
    assert "|" not in render(results[:1])


def test_only_http_urls_are_fetched() -> None:
    """A file or ftp URL never reaches urlopen."""
    with pytest.raises(OSError, match="not an http"):
        fetch("file:///etc/passwd")


def test_a_document_closed_by_robots_is_not_fetched(tmp_path: Path) -> None:
    """The site is asked once for its rules, and the closed path never."""
    asked: list[str] = []
    sites: list[str] = []

    def get(url: str) -> str:
        asked.append(url)
        return "aa"

    def robots(site: str) -> str:
        sites.append(site)
        return "User-agent: *\nDisallow: /b"

    results = check(_bundle(tmp_path), get, robots, pause=0)

    assert [r.status for r in results] == ["ok", "closed"]
    assert asked == ["https://example.org/a.pdf"]
    assert sites == ["https://example.org"]
    assert "| closed | https://example.org/b.htm | robots.txt |" in render(results)


def test_a_site_whose_rules_cannot_be_read_is_not_fetched(tmp_path: Path) -> None:
    """Without an answer on what is allowed, nothing is asked."""

    def robots(_site: str) -> str:
        msg = "timed out"
        raise OSError(msg)

    def get(url: str) -> str:
        raise AssertionError(url)

    results = check(_bundle(tmp_path), get, robots, pause=0)

    assert [r.error for r in results] == ["robots.txt: timed out"] * 2


@pytest.mark.parametrize("code", [404, 503])
def test_a_site_without_robots_is_open(
    code: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A 4xx answer means no rules; a server error is not an answer."""
    url = "https://example.org/robots.txt"

    def refuse(*_: object, **__: object) -> None:
        raise HTTPError(url, code, "no", Message(), BytesIO())

    monkeypatch.setattr(urllib.request, "urlopen", refuse)

    if code == 404:
        assert not fetch_robots("https://example.org")
    else:
        with pytest.raises(HTTPError):
            fetch_robots("https://example.org")
