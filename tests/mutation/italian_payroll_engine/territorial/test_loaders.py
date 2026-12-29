"""Loading the provincial tables of a family: one table a province."""

from __future__ import annotations

import json

import pytest

from italian_payroll_engine.bundle.loaders import Resource
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.territorial import loaders
from italian_payroll_engine.territorial.loaders import (
    load_territorial_tables,
    parse_tables,
)
from tests.mutation.italian_payroll_engine.territorial.builders import FAMILY, document


def test_the_bundle_holds_the_tables_of_thirty_seven_groups() -> None:
    """Edilizia industria: one table a Cassa (C.E.I.V. one a province).

    Milano, Bari, Cagliari and Campobasso cover more provinces.
    """
    load_territorial_tables.cache_clear()
    provinces = [sorted(t.provinces) for t in load_territorial_tables(FAMILY)]
    assert provinces == [
        ["IT-AL"],
        ["IT-AN"],
        ["IT-AO"],
        ["IT-BA", "IT-BT"],
        ["IT-BG"],
        ["IT-BO"],
        ["IT-BS"],
        ["IT-CA", "IT-SU"],
        ["IT-CB", "IT-IS"],
        ["IT-CT"],
        ["IT-CO"],
        ["IT-CS"],
        ["IT-FI"],
        ["IT-GE"],
        ["IT-LE"],
        ["IT-MT"],
        ["IT-LO", "IT-MB", "IT-MI"],
        ["IT-MO"],
        ["IT-NA"],
        ["IT-PD"],
        ["IT-PA"],
        ["IT-PR"],
        ["IT-PG"],
        ["IT-PZ"],
        ["IT-RE"],
        ["IT-RM"],
        ["IT-RO"],
        ["IT-SA"],
        ["IT-TE"],
        ["IT-TO"],
        ["IT-TN"],
        ["IT-TV"],
        ["IT-UD"],
        ["IT-VA"],
        ["IT-VE"],
        ["IT-VR"],
        ["IT-VI"],
    ]
    assert load_territorial_tables("another-family") == ()


def test_tables_keep_their_order() -> None:
    """Two tables of distinct provinces, as the documents list them."""
    tables = parse_tables(
        FAMILY,
        [
            ("territorial/x/modena.json", document()),
            (
                "territorial/x/milano.json",
                document(provinces=["IT-MI", "IT-LO"], description="Milano"),
            ),
        ],
    )
    assert [t.description for t in tables] == ["Cassa Edile di Modena", "Milano"]


def test_no_document_is_no_table() -> None:
    """An empty folder gives no table."""
    assert parse_tables(FAMILY, []) == ()


def test_a_province_of_two_tables_is_rejected() -> None:
    """IT-LO in two Casse of the family is a data error naming both files."""
    with pytest.raises(DataIntegrityError, match=r"b\.json: IT-LO .* by a\.json"):
        parse_tables(
            FAMILY,
            [
                ("a.json", document(provinces=["IT-MI", "IT-LO"])),
                ("b.json", document(provinces=["IT-LO"])),
            ],
        )


def test_a_table_of_another_family_is_rejected() -> None:
    """The family of the file is the folder it sits in."""
    with pytest.raises(DataIntegrityError, match="family 'edilizia' in the folder"):
        parse_tables(FAMILY, [("a.json", document(family="edilizia"))])


def test_an_invalid_table_is_a_data_error() -> None:
    """A validation error is reported with the path."""
    with pytest.raises(DataIntegrityError, match=r"a\.json: not a valid territorial"):
        parse_tables(FAMILY, [("a.json", document(provinces=[]))])


def test_the_loader_reads_the_folder_of_the_family(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only the files under ``territorial/<family>/`` are read."""
    listed = (
        Resource(f"territorial/{FAMILY}/modena.json", "territorial", None, "modena"),
        Resource("territorial/other/roma.json", "territorial", None, "roma"),
        Resource(f"territorial/{FAMILY}-x/rg.json", "territorial", None, "rg"),
    )
    read: list[str] = []

    def _read(path: str) -> str:
        read.append(path)
        return json.dumps(document())

    monkeypatch.setattr(
        loaders, "resources", lambda dataset: listed if dataset == "territorial" else ()
    )
    monkeypatch.setattr(loaders, "read_resource", _read)
    load_territorial_tables.cache_clear()
    try:
        (table,) = load_territorial_tables(FAMILY)
    finally:
        load_territorial_tables.cache_clear()
    assert table.provinces == frozenset({"IT-MO"})
    assert read == [f"territorial/{FAMILY}/modena.json"]
