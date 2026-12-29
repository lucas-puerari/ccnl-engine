"""Edilizia ANCE impiegati, Artt. 47 and 52: the special allowances.

Level 3, March 2026: minimo 1,452.56 and ex contingenza 519.16, 1,971.72.
Art. 47: 25% of them and of the premio di produzione; Art. 52: the
compressed-air caisson percentages of the operai (Art. 20 C) on the Art. 44
elements 1-6 and 8, and 25.82 a month in a tunnel, absorbed by the
absorbable superminimi.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.rules import _level_chain
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_CCNL = load_ccnl("edilizia-ance-impiegati")
_MARCH = date(2026, 3, 1)


def _element(code: str, amount: str, *, individual: bool = False) -> Allowance:
    return Allowance(
        code=code,
        description=code,
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2025, 1, 1), valid_until=None, value=Decimal(amount)
                ),
            )
        ),
        individual=individual,
    )


def _allowances(
    roles: frozenset[str], *extra: Allowance, count: int = 0
) -> dict[str, Decimal]:
    level = _CCNL.level_by_code("3")
    level = level.model_copy(
        update={"fixed_allowances": (*level.fixed_allowances, *extra)}
    )
    chain = _level_chain(_CCNL, level, count, roles, _MARCH, is_apprentice=False)
    return {a.code: amount for a, amount in chain.allowances}


@pytest.mark.parametrize(
    ("extra", "expected"),
    [
        ((), "492.93"),
        ((_element("premio_produzione", "100"),), "517.93"),
        ((_element("superminimo", "100", individual=True),), "492.93"),
    ],
    ids=["national", "with_premio", "superminimo_outside"],
)
def test_the_directive_staff_take_a_quarter(
    extra: tuple[Allowance, ...], expected: str
) -> None:
    """0.25 x 1,971.72 = 492.93; with a premio of 100, 0.25 x 2,071.72."""
    paid = _allowances(frozenset({"direttivo_senza_limitazione_orario"}), *extra)

    assert paid["DIRETTIVO"] == Decimal(expected)


def test_no_role_no_special_allowance() -> None:
    """Without the roles none of the Art. 47 and 52 allowances is paid."""
    paid = _allowances(frozenset())

    assert not {"DIRETTIVO", "GALLERIA", "CASSONE_0_10"} & set(paid)


@pytest.mark.parametrize(
    ("roles", "extra", "count", "code", "expected"),
    [
        (
            {"cassone_fino_10_metri"},
            (),
            0,
            "CASSONE_0_10",
            "1064.73",
        ),
        (
            {"cassone_fino_10_metri"},
            (
                _element("superminimo", "100", individual=True),
                _element("premio_produzione", "50"),
            ),
            0,
            "CASSONE_0_10",
            "1145.73",
        ),
        ({"cassone_fino_16_metri"}, (), 0, "CASSONE_10_16", "1419.64"),
        ({"cassone_fino_22_metri"}, (), 0, "CASSONE_16_22", "2366.06"),
        ({"cassone_oltre_22_metri"}, (), 0, "CASSONE_OLTRE_22", "3549.10"),
    ],
    ids=["band_1", "band_1_full_base", "band_2", "band_3", "band_4"],
)
def test_the_caisson_bands(
    roles: set[str],
    extra: tuple[Allowance, ...],
    count: int,
    code: str,
    expected: str,
) -> None:
    """54% of 1,971.72 = 1,064.73; with 100 + 50, 0.54 x 2,121.72 = 1,145.73."""
    paid = _allowances(frozenset(roles), *extra, count=count)

    assert paid[code] == Decimal(expected)


def test_the_caisson_band_of_a_quadro_takes_the_function_allowance() -> None:
    """Art. 76 counts it for Art. 52: 54% of 2,234.71 + 533.82 + 140."""
    level = _CCNL.level_by_code("7")
    roles = frozenset({"quadro", "cassone_fino_10_metri"})
    chain = _level_chain(_CCNL, level, 0, roles, _MARCH, is_apprentice=False)
    paid = {a.code: amount for a, amount in chain.allowances}

    assert paid["CASSONE_0_10"] == Decimal("1570.61")


def test_the_caisson_band_takes_the_scatti() -> None:
    """One scatto of level 3 joins the 54% base."""
    level = _CCNL.level_by_code("3")
    roles = frozenset({"cassone_fino_10_metri"})
    chain = _level_chain(_CCNL, level, 1, roles, _MARCH, is_apprentice=False)
    paid = {a.code: amount for a, amount in chain.allowances}

    assert chain.seniority > 0
    assert paid["CASSONE_0_10"] == (
        (Decimal("1971.72") + chain.seniority) * Decimal("0.54")
    ).quantize(Decimal("0.01"))


def test_the_higher_band_absorbs_the_lower() -> None:
    """Two bands stated: only the higher, 72%, is paid."""
    paid = _allowances(frozenset({"cassone_fino_10_metri", "cassone_fino_16_metri"}))

    assert "CASSONE_0_10" not in paid
    assert paid["CASSONE_10_16"] == Decimal("1419.64")


def _run(roles: frozenset[str], *elements: IndividualElement) -> dict[str, Decimal]:
    result = regular_period(
        employment=Employment(
            ccnl_id="edilizia-ance-impiegati",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            seniority=SeniorityFact.since(
                date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            roles=roles,
            individual_elements=elements,
        ),
        month=3,
    )
    return {
        i.item_id.removeprefix("allowance_").split("_2026")[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("allowance_")
    }


@pytest.mark.parametrize(
    ("elements", "expected"),
    [
        ((), "25.82"),
        (
            (IndividualElement("superminimo", Decimal(10), True, date(2026, 3, 1)),),
            "15.82",
        ),
        ((IndividualElement("superminimo_merito", Decimal(10)),), "25.82"),
    ],
    ids=["whole", "absorbable", "merit"],
)
def test_the_tunnel_allowance_and_its_absorption(
    elements: tuple[IndividualElement, ...], expected: str
) -> None:
    """25.82 less an absorbable superminimo of 10; a merit one keeps it whole."""
    paid = _run(frozenset({"lavori_galleria"}), *elements)

    assert paid["GALLERIA"] == Decimal(expected)


def test_the_directive_allowance_is_paid_whole_beside_a_superminimo() -> None:
    """The deduction lowers the superminimo the employer states, not the 492.93."""
    paid = _run(
        frozenset({"direttivo_senza_limitazione_orario"}),
        IndividualElement("superminimo", Decimal(100), True, date(2026, 3, 1)),
    )

    assert paid["DIRETTIVO"] == Decimal("492.93")
    assert paid["superminimo"] == Decimal("100.00")


@pytest.mark.parametrize(("rate", "valid"), [("2", True), ("2.01", False)])
def test_a_percentage_supplement_reaches_twice_its_base(rate: str, valid: bool) -> None:
    """180% of Art. 20 C fits; above 200% is rejected."""
    allowance = _element("X", "0")
    data = allowance.model_dump() | {"percentage_rate": Decimal(rate)}
    if valid:
        assert Allowance.model_validate(data).percentage_rate == Decimal(rate)
    else:
        with pytest.raises(ValueError, match="less than or equal to 2"):
            Allowance.model_validate(data)


@pytest.mark.parametrize(
    "roles",
    [
        frozenset(),
        frozenset({"cassone_fino_10_metri"}),
        frozenset({"cash_handler_with_error_liability"}),
        frozenset({"direttivo_senza_limitazione_orario", "lavori_galleria"}),
    ],
    ids=["none", "caisson", "cash", "directive_tunnel"],
)
def test_the_overtime_hour_keeps_the_art_44_elements(roles: frozenset[str]) -> None:
    """Art. 54: (1,452.56 + 519.16 + 10.33) / 173 x 1.35 = 15.47, any role."""
    result = regular_period(
        employment=Employment(
            ccnl_id="edilizia-ance-impiegati",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            seniority=SeniorityFact.since(
                date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            roles=roles,
        ),
        month=3,
        events=(OvertimeEvent(date(2026, 3, 10), Decimal(1)),),
    )
    (item,) = [i for i in result.pay_items if "evt0" in i.item_id]

    assert item.amount == Decimal("15.47")
