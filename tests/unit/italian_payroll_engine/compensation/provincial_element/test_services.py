"""The Commercio terzo elemento nazionale and the provincial element fact."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.provincial_element.services import (
    without_replaced_elements,
)

_ALIMENTARI = "alimentari-pmi-unionalimentari"


@pytest.mark.parametrize(
    ("kind", "in_force", "day", "expected"),
    [
        # The EGR of level 4, the only element a company premium replaces.
        ("second_level_premium", None, date(2027, 1, 1), ("EGR",)),
        # Stated true: left out, nothing unknown.
        ("second_level_premium", True, date(2027, 1, 1), ()),
        # No element of the other kind: the CCNL is kept whole.
        ("provincial_element", None, date(2027, 1, 1), ()),
    ],
    ids=["unknown", "replaced", "other-kind"],
)
def test_the_elements_of_each_kind_apart(
    kind: str, in_force: bool | None, day: date, expected: tuple[str, ...]
) -> None:
    """Only the elements of the kind, of the level, in force on the day."""
    ccnl = load_ccnl(_ALIMENTARI)
    kept, unknown = without_replaced_elements(ccnl, "4", kind, in_force, day)
    codes = {a.code for lv in kept.levels for a in lv.fixed_allowances}

    assert unknown == expected
    assert ("EGR" in codes) is (kind == "provincial_element")
    assert (kept is ccnl) is (kind == "provincial_element")


_CHIMICA = "chimica-farmaceutica-federchimica"


@pytest.mark.parametrize(
    ("in_force", "kept_codes"),
    [(None, {"ELEMENTO_PEREQUATIVO"}), (True, set())],
    ids=["unknown", "replaced"],
)
def test_an_element_paid_when_unstated_stays_unknown(
    in_force: bool | None,
    kept_codes: set[str],
) -> None:
    """Chimica: the elemento perequativo stays while the premium is unknown.

    It is not reported as left out, and stated true it goes on every level.
    """
    ccnl = load_ccnl(_CHIMICA)
    kept, unknown = without_replaced_elements(
        ccnl, "D1", "second_level_premium", in_force, date(2026, 3, 1)
    )

    assert unknown == ()
    for level in (lv for lv in kept.levels if not lv.subsectors):
        codes = {a.code for a in level.fixed_allowances}
        assert codes & {"ELEMENTO_PEREQUATIVO"} == kept_codes
        assert "EDR" in codes
