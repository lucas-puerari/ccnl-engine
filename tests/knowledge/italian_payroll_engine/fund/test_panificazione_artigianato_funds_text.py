"""Artisan bakeries: EBNA and SAN.ARTI., and the pay a firm owes in their place.

Signed text of 6 June 2024, PDF pages of the FLAI print.

- Art. 14 (pp. 42-43): "euro 11,65 mensili per dodici mensilità (dovuta per intero
  anche per i lavoratori con contratto part-time e con contratto di
  apprendistato)"; the firms that do not pay it owe each worker "€ 30,00 lordi
  mensili per 13 mensilità".
- Art. 15 (p. 44): SAN.ARTI., "€ 10.42 mensili per 12 mensilità", the fixed terms of
  twelve months at least included; without it an E.A.R. "pari a 25 € lordi mensili
  per 13 mensilità cosi come previsto dall'art. 14".

May 2026: B2 1,779.52, A2 1,926.17.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("panificazione-artigianato-confartigianato")

_BOTH = frozenset({"ebna", "sanarti"})
_NONE: frozenset[str] = frozenset()
_HALF: dict[str, Any] = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}
_APPRENTICE: dict[str, Any] = {
    "level_code": "A2",
    "contract_type": Apprentice(2, programme_months=54),
}


def _run(
    *events: WorkEvent,
    funds: frozenset[str] | None = _BOTH,
    kind: str = "regular",
    month: int = 5,
    last: date | None = None,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    return run(
        kind,
        month,
        ccnl="panificazione-artigianato-confartigianato",
        hired=date(2026, 1, 1),
        period=EmploymentPeriod(date(2026, 1, 1), last),
        events=events,
        employment={"level_code": "B2", "category": WorkerCategory.OPERAIO} | worker,
        employer={"contractual_funds": funds},
    )


def test_what_the_firm_pays_the_funds() -> None:
    """The whole amounts also for a half time; 10% to INPS on the services.

    EBNA: 43.84 euro a year of services (p. 43), 0.37 a month; SAN.ARTI. 1.04.
    """
    for worker in ({}, _HALF, _APPRENTICE):
        result = _run(**worker)
        assert amounts(result, "ebna_2026") == [Decimal("11.65"), Decimal("0.37")]
        assert amounts(result, "sanarti_2026") == [Decimal("10.42"), Decimal("1.04")]
        assert amounts(result, "allowance_ebna_element") == []
        assert amounts(result, "allowance_sanarti_element") == []


@pytest.mark.parametrize(
    ("worker", "ebna", "sanarti", "gross"),
    [
        pytest.param({}, "30.00", "25.00", "1834.52", id="full-time"),
        pytest.param(_HALF, "15.00", "12.50", "917.26", id="half-time"),
        pytest.param(_APPRENTICE, "21.00", "17.50", "1386.82", id="apprentice-at-70"),
    ],
)
def test_a_firm_that_pays_no_fund_owes_the_element(
    worker: dict[str, Any], ebna: str, sanarti: str, gross: str
) -> None:
    """The two elements are pay of the month, added to that of the level."""
    result = _run(funds=_NONE, **worker)

    assert amounts(result, "allowance_ebna_element") == [Decimal(ebna)]
    assert amounts(result, "allowance_sanarti_element") == [Decimal(sanarti)]
    assert amounts(result, "ebna_2026") == amounts(result, "sanarti_2026") == []
    assert result.period_gross == Decimal(gross)


def test_the_element_on_the_thirteenth() -> None:
    """Thirteen payments: 1,779.52 and 55.00 in December."""
    paid, unpaid = (
        _run(funds=funds, kind="thirteenth", month=12).period_gross
        for funds in (_BOTH, _NONE)
    )

    assert (paid, unpaid) == (Decimal("1779.52"), Decimal("1834.52"))


def test_the_element_is_in_the_hour() -> None:
    """Art. 24 bis (p. 65): 30% "sulla retribuzione globale di fatto".

    P. 38: the element "incide su tutti gli istituti retributivi".  Ten hours are
    1,779.52 / 173 x 13 = 133.72, or 1,834.52 / 173 x 13 = 137.85.
    """
    overtime = OvertimeEvent(date(2026, 5, 5), Decimal(10))

    for funds, pay in ((_BOTH, "133.72"), (_NONE, "137.85")):
        result = _run(overtime, funds=funds)
        assert sum(amounts(result, "2026-05-regular_evt0")) == Decimal(pay)


def test_the_superminimo_is_in_the_hour() -> None:
    """The same globale di fatto: (1,779.52 + 100.00) / 173 x 13 = 141.24."""
    own = (IndividualElement("superminimo", Decimal(100)),)
    overtime = OvertimeEvent(date(2026, 5, 5), Decimal(10))
    result = _run(overtime, individual_elements=own)

    assert sum(amounts(result, "2026-05-regular_evt0")) == Decimal("141.24")


def test_the_funds_not_stated() -> None:
    """The element is not paid, and the run asks which funds the firm pays."""
    result = _run(funds=None)

    assert result.period_gross == Decimal("1779.52")
    assert amounts(result, "allowance_") == amounts(result, "ebna_2026") == []
    assert "contractual_funds_unknown" in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("last", "fund", "element"),
    [
        pytest.param(
            date(2026, 12, 31), ["10.42", "1.04"], ["25.00"], id="twelve-months"
        ),
        pytest.param(date(2026, 11, 30), [], [], id="eleven-months"),
    ],
)
def test_the_fixed_term_and_the_health_fund(
    last: date, fund: list[str], element: list[str]
) -> None:
    """A term of twelve months at least; the EBNA quota is of every worker."""
    term: dict[str, Any] = {"contract_type": FixedTerm(renewals=0), "last": last}
    enrolled, without = _run(**term), _run(funds=_NONE, **term)

    assert amounts(enrolled, "sanarti_2026") == [Decimal(a) for a in fund]
    assert amounts(without, "allowance_sanarti_element") == list(map(Decimal, element))
    assert amounts(without, "allowance_ebna_element") == [Decimal(30)]
