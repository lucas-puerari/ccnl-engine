"""The levels of an agreement INPS charges other rates than the sector's."""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_the_groups_of_the_owners_of_buildings() -> None:
    """Art. 110 c. 2: D1 with the porters, D2, D3 and D4 with the clerks."""
    meta = load_ccnl("portieri-fabbricati-confedilizia").meta
    levels = [level.code for level in load_ccnl(meta.ccnl_id).levels]
    groups = {code: meta.insured_group(code) for code in levels}
    assert {c for c, g in groups.items() if g == "fabbricati_portieri"} == {
        *(f"A{n}" for n in range(1, 10)),
        "D1",
    }
    assert {c for c, g in groups.items() if g == "fabbricati_impiegati"} == {
        *("C1", "C2", "C3", "C4", "C4_PRIMO_IMPIEGO"),
        *("D2", "D3", "D4"),
    }
    assert {c for c, g in groups.items() if g is None} == {f"B{n}" for n in range(1, 6)}


def test_an_agreement_without_groups() -> None:
    """Every level pays the rates of the sector."""
    assert load_ccnl("commercio-confcommercio").meta.insured_group("4") is None
