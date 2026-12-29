"""Check that each source of the bundle is still reachable and unchanged.

Every source object of the knowledge bundle that carries a ``url`` and a
``sha256`` names the document a value was read from.  This script fetches
each URL once and compares the SHA-256 of what it serves with the hash on
record.  It never writes the bundle nor stores what it downloads: a changed
document needs a review, not a silent new hash.

A document that changed is not always an error (an HTML page moves, a
publisher re-encodes a PDF), and a site can refuse automated clients, so
the report never fails: the monthly job publishes it for the maintainer.

The check is polite: it asks each site for one document at a time, waits
between two requests to the same site, and leaves out what the site's
``robots.txt`` closes to automated clients.

Run with::

    uv run python scripts/provenance/source/check.py
"""

from __future__ import annotations

import argparse
import base64
import contextlib
import hashlib
import json
import sys
import time
import urllib.request
from collections import defaultdict
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from http.client import HTTPException
from pathlib import Path
from typing import Final
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.provenance.rules import KNOWLEDGE_DIR

#: Seconds before a request gives up.
TIMEOUT: Final = 60
#: Identifies the check to the publishers.
USER_AGENT: Final = "italian-payroll-engine-source-check/1.0"

#: Seconds between two requests to the same site.
PAUSE: Final = 1.0
_CLIENT_ERROR: Final = range(400, 500)

#: Returns the SHA-256 of what a URL serves; raises ``OSError`` when it fails.
Fetch = Callable[[str], str]
#: Returns the ``robots.txt`` of a site; raises ``OSError`` when it fails.
Robots = Callable[[str], str]
#: The hashes on record and the files citing it, by URL.
Sources = dict[str, tuple[set[str], set[str]]]


@dataclass(frozen=True)
class Result:
    """The outcome of one URL."""

    url: str
    expected: frozenset[str]
    files: frozenset[str]
    actual: str | None = None
    error: str | None = None
    closed: bool = False

    @property
    def status(self) -> str:
        """``closed`` by robots.txt, ``unreachable``, ``changed`` or ``ok``."""
        if self.closed:
            return "closed"
        if self.error is not None:
            return "unreachable"
        return "ok" if self.actual in self.expected else "changed"


def _objects(value: object) -> Iterator[dict[str, object]]:
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _objects(child)
    elif isinstance(value, list):
        for child in value:
            yield from _objects(child)


def sources(root: Path = KNOWLEDGE_DIR) -> Sources:
    """Return each source URL with the hashes on record and the files citing it.

    Returns:
        ``{url: (hashes, files)}``, in URL order.
    """
    found: Sources = {}
    for path in sorted(root.rglob("*.json")):
        file = path.relative_to(root).as_posix()
        for obj in _objects(json.loads(path.read_text(encoding="utf-8"))):
            url, sha = obj.get("url"), obj.get("sha256")
            if isinstance(url, str) and isinstance(sha, str):
                hashes, files = found.setdefault(url, (set(), set()))
                hashes.add(sha)
                files.add(file)
    return dict(sorted(found.items()))


def digest(body: bytes) -> str:
    """Return the SHA-256 of a document.

    The CNEL archive serves a PDF in base64 inside a JSON answer that also
    carries the time of the request: the document is the PDF alone.

    Returns:
        The hex digest.
    """
    if body.startswith(b"{"):
        with contextlib.suppress(ValueError, KeyError, TypeError):
            body = base64.b64decode(json.loads(body)["model"]["fileContent"])
    return hashlib.sha256(body).hexdigest()


def fetch(url: str) -> str:
    """Download ``url`` and return the SHA-256 of the document.

    Returns:
        The hex digest.

    Raises:
        OSError: If the URL is not http(s) or the request fails.
    """
    if not url.startswith(("https://", "http://")):
        msg = f"not an http(s) URL: {url}"
        raise OSError(msg)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})  # noqa: S310
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:  # noqa: S310
        return digest(response.read())


def fetch_robots(site: str) -> str:
    """Download the ``robots.txt`` of ``site`` (scheme and host).

    Returns:
        Its text; empty when the site has none (any 4xx answer).

    Raises:
        HTTPError: If the site answers with a server error.
    """
    request = urllib.request.Request(  # noqa: S310
        f"{site}/robots.txt", headers={"User-Agent": USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:  # noqa: S310
            body: bytes = response.read()
    except HTTPError as error:
        if error.code in _CLIENT_ERROR:
            return ""
        raise
    return body.decode("utf-8", errors="replace")


def _check(url: str, hashes: set[str], files: set[str], get: Fetch) -> Result:
    expected, cited = frozenset(hashes), frozenset(files)
    try:
        return Result(url, expected, cited, actual=get(url))
    except (OSError, HTTPException, ValueError) as error:
        return Result(url, expected, cited, error=str(error) or type(error).__name__)


def _check_site(
    site: str, found: Sources, get: Fetch, robots: Robots, pause: float
) -> list[Result]:
    """Check the documents of one site, one after the other.

    Returns:
        One result per URL.
    """
    rules = RobotFileParser()
    try:
        rules.parse(robots(site).splitlines())
    except (OSError, HTTPException, ValueError) as error:
        reason = f"robots.txt: {error or type(error).__name__}"
        return [
            Result(url, frozenset(hashes), frozenset(files), error=reason)
            for url, (hashes, files) in found.items()
        ]
    results = []
    for url, (hashes, files) in found.items():
        if not rules.can_fetch(USER_AGENT, url):
            cited = frozenset(files)
            results.append(Result(url, frozenset(hashes), cited, closed=True))
            continue
        time.sleep(pause)
        results.append(_check(url, hashes, files, get))
    return results


def check(
    root: Path = KNOWLEDGE_DIR,
    get: Fetch = fetch,
    robots: Robots = fetch_robots,
    workers: int = 8,
    pause: float = PAUSE,
) -> list[Result]:
    """Fetch every source of the bundle and compare its hash.

    Returns:
        One result per URL, in URL order.
    """
    sites: dict[str, Sources] = defaultdict(dict)
    for url, cited in sources(root).items():
        parts = urlsplit(url)
        sites[f"{parts.scheme}://{parts.netloc}"][url] = cited
    with ThreadPoolExecutor(max_workers=workers) as pool:
        groups = pool.map(
            lambda item: _check_site(item[0], item[1], get, robots, pause),
            sites.items(),
        )
        return sorted((r for group in groups for r in group), key=lambda r: r.url)


def render(results: list[Result]) -> str:
    """Render the results as Markdown: counts, then each URL not ``ok``.

    Returns:
        The report.
    """
    counts = {
        s: sum(r.status == s for r in results)
        for s in ("ok", "changed", "unreachable", "closed")
    }
    lines = [
        "## Sources",
        "",
        (
            f"{len(results)} URLs: {counts['ok']} ok, {counts['changed']} changed, "
            f"{counts['unreachable']} unreachable, "
            f"{counts['closed']} closed to automated clients."
        ),
    ]
    bad = [r for r in results if r.status != "ok"]
    if bad:
        lines += ["", "| Status | URL | Detail | Cited by |", "|---|---|---|---|"]
        lines += [
            f"| {r.status} | {r.url} | {r.error or r.actual or 'robots.txt'} "
            f"| {', '.join(f'`{f}`' for f in sorted(r.files))} |"
            for r in bad
        ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Print the report.

    Returns:
        Always 0: the report informs the maintainer, it gates nothing.
    """
    parser = argparse.ArgumentParser(description="Check the sources of the bundle.")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)
    print(render(check(workers=args.workers)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
