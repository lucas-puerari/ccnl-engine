"""A damaged bundle is reported with the resource and the way to repair it."""

from __future__ import annotations

import gzip
import locale
import zipfile
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.bundle import loaders
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.provenance.ruleset.models import source_hash

if TYPE_CHECKING:
    from pathlib import Path

_PATH = "sector/2026/sample.json"
_REINSTALL = "reinstall italian-payroll-engine: the bundled knowledge is damaged"


def _refusal(monkeypatch: pytest.MonkeyPatch, folder: Path) -> tuple[str, str | None]:
    resource = loaders.Resource(_PATH, "sector", 2026, None, "sha256:0")
    monkeypatch.setattr(loaders, "_manifest", lambda: {_PATH: resource})
    monkeypatch.setattr(loaders, "resource_dir", lambda _path: folder)
    with pytest.raises(DataIntegrityError) as refused:
        loaders.read_resource(_PATH)
    return str(refused.value), refused.value.remediation


def test_compressed_resource_is_preferred(tmp_path: Path) -> None:
    """The compressed variant takes precedence over the plain file."""
    archive = tmp_path / "bundle.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("sample.json", '"plain"')
        bundle.writestr("sample.json.gz", gzip.compress('"città"'.encode()))
    with zipfile.ZipFile(archive) as bundle:
        assert loaders.read_bundled(zipfile.Path(bundle), "sample.json") == '"città"'


def test_plain_resource_is_utf8_in_the_c_locale(tmp_path: Path) -> None:
    """An unpacked UTF-8 resource does not depend on the machine's locale."""
    (tmp_path / "sample.json").write_bytes('"città"'.encode())
    previous = locale.setlocale(locale.LC_CTYPE)
    try:
        locale.setlocale(locale.LC_CTYPE, "C")
        assert loaders.read_bundled(tmp_path, "sample.json") == '"città"'
    finally:
        locale.setlocale(locale.LC_CTYPE, previous)


def test_manifest_refuses_an_unlisted_resource() -> None:
    """A resource not registered with the bundle is identified by its full path."""
    with pytest.raises(FileNotFoundError) as caught:
        loaders.read_resource(_PATH)
    assert str(caught.value) == f"the knowledge manifest lists no resource {_PATH!r}"


def test_verification_cache_is_keyed_by_path_and_hash(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A verified resource does not exempt another resource from verification."""
    monkeypatch.setattr(loaders, "_VERIFIED", set())
    digest = source_hash({})
    first = loaders.Resource("first", "sector", 2026, None, digest)
    second = loaders.Resource("second", "sector", 2026, None, digest)
    loaders._verify(first, "{}")
    loaders._verify(first, "not JSON")
    with pytest.raises(DataIntegrityError):
        loaders._verify(second, '{"changed": true}')


def test_a_listed_resource_that_is_missing_is_named(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The manifest lists it and the folder is empty."""
    message = f"{_PATH}: the manifest lists it but the bundle does not hold it"

    assert _refusal(monkeypatch, tmp_path) == (message, _REINSTALL)


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        (
            b"\xff",
            (
                "the bundled resource cannot be read: 'utf-8' codec can't decode "
                "byte 0xff in position 0: invalid start byte"
            ),
        ),
        (
            b"{",
            (
                "the bundled resource is not valid JSON: Expecting property name "
                "enclosed in double quotes: line 1 column 2 (char 1)"
            ),
        ),
        (b"{}", "the content does not match the manifest hash"),
    ],
    ids=["not-text", "not-json", "other-content"],
)
def test_a_damaged_resource_says_how_it_is_damaged(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, content: bytes, reason: str
) -> None:
    """Each kind of damage has its message, and the same remedy."""
    (tmp_path / "sample.json").write_bytes(content)

    assert _refusal(monkeypatch, tmp_path) == (f"{_PATH}: {reason}", _REINSTALL)
