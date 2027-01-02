"""The element of an omitted fund among the allowances of the level.

The hand figures of the whole runs are those of the text test of the clauses.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.fund.health.alternative.pay.rules import (
    element_code,
    with_fund_elements,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.employment.inputs import Contract
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("commercio-confcommercio")

_CCNL = load_ccnl("commercio-confcommercio")
_GROUPED = "informatica-pmi-unimatica"
_MARCH = date(2026, 3, 31)


def _added(
    paid: frozenset[str] | None,
    *,
    level: str = "4",
    province: str | None = "IT-MI",
    contract: Contract | None = None,
    ccnl: CCNL = _CCNL,
    day: date = _MARCH,
) -> dict[str, tuple[Allowance, ...]]:
    request = SimpleNamespace(
        level_code=level,
        employer=SimpleNamespace(contractual_funds=paid, subsector=None),
        contract_type=contract or Permanent(),
        employment_period=None,
        fund_opt_ins=None,
        work_province=province,
        weekly_hours=None,
    )
    changed = with_fund_elements(
        ccnl, cast("PeriodCalculationRequest", request), day, None
    )
    return {
        new.code: new.fixed_allowances[len(old.fixed_allowances) :]
        for old, new in zip(ccnl.levels, changed.levels, strict=True)
    }


@pytest.mark.parametrize(
    ("paid", "level", "province", "codes"),
    [
        (None, "4", "IT-MI", []),
        ({"ebt", "fondo_est"}, "4", "IT-MI", []),
        (set(), "4", "IT-MI", ["ebt_element", "fondo_est_element"]),
        ({"ebt", "fondo_est"}, "4", "IT-RM", ["sanimpresa_element"]),
        ({"ebt"}, "Q", "IT-MI", ["quas_element"]),
    ],
    ids=["unstated", "paid", "none", "lazio", "quadro"],
)
def test_the_funds_whose_element_is_pay(
    paid: set[str] | None, level: str, province: str, codes: list[str]
) -> None:
    """Those the employer omits and that cover the worker, on every level."""
    stated = None if paid is None else frozenset(paid)
    added = _added(stated, level=level, province=province)
    assert {tuple(a.code for a in lines) for lines in added.values()} == {tuple(codes)}


def test_a_worker_the_fund_leaves_out_has_no_element() -> None:
    """Art. 106 enrols the permanent workers: a fixed term is owed the EBT only."""
    lines = _added(frozenset(), contract=FixedTerm())["4"]
    assert [a.code for a in lines] == ["ebt_element"]


def test_the_line_of_the_element() -> None:
    """0.30% of paga base and contingenza, 14 times, in the TFR base."""
    lines = _added(frozenset())
    ebt, est = lines["4"]
    assert ebt.monthly.value_at(date(2000, 1, 1)) == Decimal("5.35")
    assert lines["1"][0].monthly.value_at(_MARCH) == Decimal("7.51")
    assert est.monthly.value_at(_MARCH) == Decimal("16.00")
    assert est.individual
    assert est.months_per_year is None
    assert est.tfr_relevant
    assert est.apprenticeship_pct_relevant
    assert est.part_time_proportionable
    assert est.description == (
        "elemento distinto in place of Fondo EST, assistenza sanitaria "
        "integrativa, Art. 106"
    )


def test_the_flags_of_the_fund_reach_the_line() -> None:
    """Twelve payments, out of the TFR base, when the clause says so."""
    funds = tuple(
        f.model_copy(
            update={"alternative_extra_months": False, "alternative_tfr": False}
        )
        for f in _CCNL.parameters.health_funds
    )
    parameters = _CCNL.parameters.model_copy(update={"health_funds": funds})
    ccnl = _CCNL.model_copy(update={"parameters": parameters})
    (line,) = _added(frozenset({"ebt"}), ccnl=ccnl)["4"]
    assert line.months_per_year == 12
    assert line.tfr_relevant is False
    assert element_code(funds[0]) == "ebt_element"


def test_an_element_posted_apart_is_no_allowance() -> None:
    """Without the flag of the clause the fund posts it as before."""
    flowers = load_ccnl("fiori-recisi-ancef")
    assert set(_added(frozenset(), ccnl=flowers).values()) == {()}


@pytest.mark.parametrize(
    "paid", [set(), {"ebipro"}, {"cadiprof"}], ids=["neither", "ebipro", "cadiprof"]
)
def test_a_fund_owes_the_element_another_one_holds(paid: set[str]) -> None:
    """Studi: 43.00 for the two funds, once, though the other one is paid."""
    studi = load_ccnl("studi-professionali-confprofessioni")
    (line,) = _added(frozenset(paid), ccnl=studi, level="3")["3"]
    assert line.code == "cadiprof_element"
    assert line.monthly.value_at(_MARCH) == Decimal(43)
    assert not line.part_time_proportionable
    assert not line.apprenticeship_pct_relevant


def test_both_funds_paid_owe_no_element() -> None:
    """The unified contribution of the Studi: nothing in its place."""
    studi = load_ccnl("studi-professionali-confprofessioni")
    paid = frozenset({"cadiprof", "ebipro"})
    assert set(_added(paid, ccnl=studi, level="3").values()) == {()}


def test_a_payment_beyond_the_months_is_in_the_thirteenth() -> None:
    """Thirteen of the fourteen of the CCNL: 30.00, and not a twelfth more."""
    ebna = load_ccnl("logistica-trasporto-confetra").parameters.health_funds
    funds = tuple(
        f.model_copy(update={"subsectors": None}) for f in ebna if f.code == "ebna"
    )
    parameters = _CCNL.parameters.model_copy(update={"health_funds": funds})
    ccnl = _CCNL.model_copy(update={"parameters": parameters})
    (line,) = _added(frozenset(), ccnl=ccnl)["4"]
    assert line.months_per_year == 13
    assert line.monthly.value_at(_MARCH) == Decimal(30)


def test_a_level_not_yet_in_force_has_no_rate() -> None:
    """A day before the tables of the file: the fixed amounts alone."""
    funds = tuple(f for f in _CCNL.parameters.health_funds if f.code == "ebt")
    parameters = _CCNL.parameters.model_copy(update={"health_funds": funds})
    ccnl = _CCNL.model_copy(update={"parameters": parameters})
    (line,) = _added(frozenset(), ccnl=ccnl, day=date(2012, 1, 1))["4"]
    assert line.monthly.value_at(_MARCH) == 0


@pytest.mark.parametrize(
    ("paid", "codes"),
    [
        (set(), ["bilateralita_confapi_element"]),
        ({"bilateralita_confapi"}, []),
        ({"bilateralita_confapi_rls"}, []),
    ],
    ids=["none", "first-way", "second-way"],
)
def test_the_ways_of_a_group_owe_one_element(paid: set[str], codes: list[str]) -> None:
    """The bilateral funds with an RLS or without one are the same funds."""
    lines = _added(frozenset(paid), level="5", ccnl=load_ccnl(_GROUPED))["5"]
    assert [a.code for a in lines] == codes


@pytest.mark.parametrize(
    ("paid", "elements"),
    [
        (None, {}),
        ({"ebifarm", "fasifar"}, {}),
        ({"ebifarm"}, {"fasifar_element": Decimal(25)}),
        (set(), {"ebifarm_element": Decimal("1.69"), "fasifar_element": Decimal(25)}),
    ],
    ids=["unstated", "both", "one", "none"],
)
def test_a_fund_paid_by_default_owes_its_element_once_left_out(
    paid: set[str] | None, elements: dict[str, Decimal]
) -> None:
    """Farmacie arts. 49 and 97: 25.00, and 0.11% of 1,532.42 = 1.69."""
    stated = None if paid is None else frozenset(paid)
    lines = _added(stated, ccnl=load_ccnl("farmacie-private-h121"))["4"]

    assert {a.code: round(a.monthly.value_at(_MARCH), 2) for a in lines} == elements
    assert {a.months_per_year for a in lines} <= {None}  # every one of the 14
