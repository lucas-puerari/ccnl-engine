"""The ratei of the year of a termination: which elements, which share."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.ratei.rules import (
    bargained_in,
    open_to_contract,
    ratei_elements,
    ratei_share,
)
from italian_payroll_engine.compensation.equalisation.rules import (
    elements_of,
    equalisation_outcome,
)
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
)
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.equalisation.models import (
        EqualisationElement,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_PERMANENT = Permanent()
_CCNL = load_ccnl("igiene-ambientale-utilitalia")
_IGIENE = elements_of(_CCNL)
_CRA = next(e for e in _IGIENE if e.code == "CRA")
_CONFAPI = elements_of(load_ccnl("metalmeccanico-confapi"))


def _company(valid_from: date, valid_until: date | None = None) -> SecondLevelElement:
    return SecondLevelElement(
        "premio",
        Decimal(10),
        SecondLevelAgreement.COMPANY,
        valid_from=valid_from,
        valid_until=valid_until,
    )


def _request(
    *,
    year: int = 2026,
    hired: date = date(2020, 1, 1),
    ended: date | None = date(2026, 6, 20),
    period: bool = True,
    premium: bool | None = False,
    company: tuple[SecondLevelElement, ...] = (),
    contract: Permanent | FixedTerm | Apprentice = _PERMANENT,
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=year, month=6),
            employment_period=EmploymentPeriod(hired, ended) if period else None,
            contract_type=contract,
            employer=SimpleNamespace(
                second_level_premium=premium, second_level_elements=company
            ),
        ),
    )


def _codes(elements: tuple[EqualisationElement, ...]) -> list[str]:
    return [e.code for e in elements]


@pytest.mark.parametrize(
    ("year", "codes"),
    [(2026, ["CRA", "ERAP_2026"]), (2027, ["CRA", "ERAP_2027"]), (2028, ["CRA"])],
)
def test_the_elements_of_the_year_of_a_termination(year: int, codes: list[str]) -> None:
    """Each ERAP in its competence year, the C.R.A. every year."""
    chosen = ratei_elements(_IGIENE, _request(year=year), RunKind.TERMINATION)
    assert _codes(chosen) == codes


@pytest.mark.parametrize("kind", [RunKind.REGULAR, RunKind.THIRTEENTH])
def test_only_a_termination_run_pays_ratei(kind: RunKind) -> None:
    """A regular or extra-month run pays none."""
    assert ratei_elements(_IGIENE, _request(), kind) == ()


def test_a_company_premium_closes_the_ratei() -> None:
    """The employer stating a premio di risultato owes none."""
    request = _request(premium=True)
    assert ratei_elements(_IGIENE, request, RunKind.TERMINATION) == ()


def test_an_unstated_premium_keeps_the_ratei() -> None:
    """Unknown, the elements stay so the run names the missing fact."""
    request = _request(premium=None)
    assert _codes(ratei_elements(_IGIENE, request, RunKind.TERMINATION)) == [
        "CRA",
        "ERAP_2026",
    ]


def test_an_element_without_the_flag_pays_no_ratei() -> None:
    """The metalworking elemento perequativo keeps its year-before rule."""
    assert ratei_elements(_CONFAPI, _request(), RunKind.TERMINATION) == ()


@pytest.mark.parametrize(
    ("company", "bargained"),
    [
        ((_company(date(2026, 12, 31)),), True),
        ((_company(date(2020, 1, 1), date(2026, 1, 1)),), True),
        ((_company(date(2027, 1, 1)),), False),
        ((_company(date(2020, 1, 1), date(2025, 12, 31)),), False),
        ((), False),
    ],
    ids=["from-last-day", "until-first-day", "next-year", "last-year", "none"],
)
def test_the_bargaining_of_the_year(
    company: tuple[SecondLevelElement, ...],
    bargained: bool,
) -> None:
    """An element covering a day of the year closes it, at both edges."""
    request = _request(company=company)
    assert bargained_in(request, 2026) is bargained
    chosen = ratei_elements(_IGIENE, request, RunKind.TERMINATION)
    assert bool(chosen) is not bargained


@pytest.mark.parametrize(
    ("hired", "ended", "share"),
    [
        (date(2020, 1, 1), date(2026, 6, 20), Decimal(6) / 12),
        (date(2020, 1, 1), date(2026, 6, 14), Decimal(5) / 12),
        (date(2020, 1, 1), date(2026, 6, 15), Decimal(6) / 12),
        (date(2026, 3, 18), date(2026, 12, 31), Decimal(9) / 12),
        (date(2026, 3, 17), date(2026, 12, 31), Decimal(10) / 12),
        (date(2020, 1, 1), date(2026, 1, 14), Decimal(0)),
        (date(2020, 1, 1), date(2025, 12, 31), Decimal(0)),
        (date(2020, 1, 1), None, Decimal(0)),
    ],
    ids=[
        "june-20",
        "june-14",
        "june-15",
        "hired-18-march",
        "hired-17-march",
        "january-14",
        "ended-last-year",
        "not-ended",
    ],
)
def test_the_share_of_the_year(hired: date, ended: date | None, share: Decimal) -> None:
    """Months of the year to the last day with at least 15 days, over 12."""
    assert ratei_share(_CRA, _request(hired=hired, ended=ended)) == share


def test_no_share_without_the_employment_period() -> None:
    """A run without the employment period pays none."""
    assert ratei_share(_CRA, _request(period=False)) == 0


def _outcome(year: int, month: int, ended: date) -> list[Decimal]:
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            prior_year=PriorYearTaxFacts(),
            period_id=PeriodId(year=year, month=month),
            level_code="C2s",
            employment_period=EmploymentPeriod(date(2020, 1, 1), ended),
            individual_elements=(),
            weekly_hours=None,
            full_time_weekly_hours=None,
            employer=SimpleNamespace(
                second_level_premium=False, second_level_elements=(), options={}
            ),
        ),
    )
    outcome = equalisation_outcome(request, _CCNL, RunKind.TERMINATION)
    return [e.amount for e in outcome.events]


def test_a_termination_in_june_pays_the_ratei_of_the_year() -> None:
    """Six months of 2026: 150 and 216 over twelve, times six."""
    assert _outcome(2026, 6, date(2026, 6, 20)) == [
        Decimal("75.00"),
        Decimal("108.00"),
    ]


def test_a_termination_in_february_pays_both_years() -> None:
    """The 2026 amounts, then January 2027 of the C.R.A. and the ERAP 2027."""
    assert _outcome(2027, 2, date(2027, 2, 10)) == [
        Decimal("150.00"),
        Decimal("216.00"),
        Decimal("12.50"),
        Decimal("18.00"),
    ]


@pytest.mark.parametrize(
    ("contract", "permanent_only", "owed"),
    [
        (Permanent(), True, True),
        (Apprentice(months_elapsed=3), True, True),
        (FixedTerm(renewals=0), True, False),
        (FixedTerm(renewals=0), False, True),
    ],
    ids=["permanent", "apprentice", "fixed-term", "fixed-term-of-an-open-element"],
)
def test_an_element_of_the_permanent_staff(
    contract: Permanent | FixedTerm | Apprentice, permanent_only: bool, owed: bool
) -> None:
    """A fixed-term worker is out of it, in the month and in the ratei."""
    element = _CRA.model_copy(update={"permanent_only": permanent_only})
    request = _request(contract=contract)

    assert open_to_contract(element, request) is owed
    assert ratei_elements((element,), request, RunKind.TERMINATION) == (
        (element,) if owed else ()
    )
