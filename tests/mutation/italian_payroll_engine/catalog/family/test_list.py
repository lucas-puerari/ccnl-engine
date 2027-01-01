"""The families a CCNL can name."""

from __future__ import annotations

from italian_payroll_engine.catalog.family.services import list_families
from italian_payroll_engine.catalog.loaders import load_ccnl


def test_the_families_are_listed_sorted_by_id() -> None:
    """The central catalog, which holds the family of every CCNL."""
    ids = [family.id for family in list_families()]
    meta = load_ccnl("commercio-confcommercio").meta

    assert ids == sorted(set(ids))
    assert set(meta.family.ids) <= set(ids)
