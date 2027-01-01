"""Provincial tables built in the tests: the bundle holds none yet."""

from __future__ import annotations

from typing import Any

from italian_payroll_engine.territorial.models import TerritorialTable

FAMILY = "edilizia-industria"
#: Assumed provenance: a fixture, not a sourced value.
PROVENANCE: dict[str, Any] = {"status": "assumed", "note": "test fixture"}
SOURCES: list[dict[str, Any]] = [
    {"document_id": "cassa-test", "title": "Tabelle", "kind": "tabella_retributiva"}
]


def series(
    value: str, valid_from: str = "2026-01-01", valid_until: str | None = None
) -> dict[str, Any]:
    """Return a series of one period.

    Returns:
        The JSON form of a time series.
    """
    return {
        "periods": [
            {"valid_from": valid_from, "valid_until": valid_until, "value": value}
        ]
    }


def element(code: str, kind: str, **fields: Any) -> dict[str, Any]:  # noqa: ANN401
    """Return the JSON form of an element.

    Returns:
        The element, with an assumed provenance.
    """
    return {
        "code": code,
        "description": code.upper(),
        "kind": kind,
        "provenance": PROVENANCE,
        **fields,
    }


def its(**fields: Any) -> dict[str, Any]:  # noqa: ANN401
    """Return the hourly ITS of the operai: 1.00 at level 1, 1.20 at level 2.

    Returns:
        The element.
    """
    return element(
        "its",
        "hourly_allowance",
        categories=["operaio"],
        amount_by_level={"1": series("1.00"), "2": series("1.20")},
        **fields,
    )


def document(*elements: dict[str, Any], **fields: Any) -> dict[str, Any]:  # noqa: ANN401
    """Return the JSON form of a table of Modena.

    Returns:
        The table document.
    """
    return {
        "family": FAMILY,
        "provinces": ["IT-MO"],
        "description": "Cassa Edile di Modena",
        "checked_on": "2026-12-05",
        "sources": SOURCES,
        "elements": list(elements) or [its()],
        **fields,
    }


def table(*elements: dict[str, Any], **fields: Any) -> TerritorialTable:  # noqa: ANN401
    """Return a validated table of Modena.

    Returns:
        The table.
    """
    return TerritorialTable.model_validate(document(*elements, **fields))
