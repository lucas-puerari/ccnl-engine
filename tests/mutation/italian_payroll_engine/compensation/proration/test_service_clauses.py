"""Proration at the boundaries of sector, probation and hourly clauses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.proration.services import run_proration
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import HigherDuties
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CHAIN = MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=())


def _request(
    started: date,
    ended: date | None = None,
    **changes: object,
) -> PeriodCalculationRequest:
    """State a June 2026 employment and override its explicit payroll facts.

    Returns:
        The request facts for the monthly run.
    """
    facts: dict[str, object] = {
        "employment_period": EmploymentPeriod(
            started_on=started,
            ended_on=ended,
            ended_by=TerminationCause.DISMISSAL if ended else None,
            probation_until=date(2026, 8, 1),
        ),
        "period_id": SimpleNamespace(year=2026, month=6),
        "opening_state": SimpleNamespace(accrual=SimpleNamespace(competence_runs=())),
        "weekly_rest_day": Weekday.SUNDAY,
        "work_pattern": None,
        "roles": frozenset(),
        "level_code": "4",
        "employer": EmployerProfile(headcount=Headcount(50)),
        "contract_type": None,
        "full_time_week_days": None,
        "rota": None,
        "weekly_hours": None,
        "full_time_weekly_hours": None,
        "paid_holiday_days": None,
        "individual_elements": (),
        "events": (),
        "service_percentage_pay": None,
        "home_work": None,
    }
    facts.update(changes)
    return cast("PeriodCalculationRequest", SimpleNamespace(**facts))


def test_wood_sector_pays_probation_to_the_half_month() -> None:
    """Wood art. 25: a June 10 exit in probation is paid through June 15.

    At 100 EUR per twenty-sixth, June 1-15 has 13 payable days (Sundays
    7 and 14 excluded), hence 1,300 EUR rather than June 1-10's 900.
    """
    ccnl = load_ccnl("legno-lapidei-artigianato-confartigianato")
    request = _request(
        date(2026, 5, 1),
        date(2026, 6, 10),
        employer=EmployerProfile(headcount=Headcount(50), subsector="legno"),
    )
    result = run_proration(request, ccnl, RunKind.REGULAR, WorkerCategory.IMPIEGATO)

    assert result.span == (date(2026, 6, 1), date(2026, 6, 10))
    assert result.paid_until == date(2026, 6, 15)
    assert result.notice is None
    assert result.inputs()["payable_days"] == "13"
    assert result.apply(_CHAIN).base == Decimal(1300)
    assert [name for name, _ in result.rules] == [
        "ccnl/legno-lapidei-artigianato-confartigianato:work_rules.absence_rules",
        "ccnl/legno-lapidei-artigianato-confartigianato:work_rules.probation_exit",
    ]
    assert result.issue() is None


def test_chemical_probation_needs_the_role_when_category_does_not_qualify() -> None:
    """Chemical probation clause covers office staff or special qualifications.

    A June 10 exit, with category operaio and roles unstated, cannot be
    extended to June 15 without knowing whether the special role applies.
    """
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    request = _request(date(2026, 5, 1), date(2026, 6, 10), roles=None)
    result = run_proration(request, ccnl, RunKind.REGULAR, WorkerCategory.OPERAIO)

    assert result.paid_until is None
    assert result.notice is not None
    assert result.notice.fact == "roles"
    assert result.notice.code == "probation_exit_unknown"
    assert result.inputs()["employed_until"] == "2026-06-10"
    assert result.issue() == result.notice
    assert [name for name, _ in result.rules] == [
        "ccnl/chimica-farmaceutica-federchimica:work_rules.absence_rules",
        "ccnl/chimica-farmaceutica-federchimica:hourly_divisor[2006-05-10]",
    ]


def test_special_chemical_role_qualifies_for_probation_pay() -> None:
    """Chemical probation clause pays a special qualification through June 15.

    The worker has ended June 10, but the stated special role makes the
    last five days of the first half payable, unlike an ordinary operaio.
    """
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    request = _request(
        date(2026, 5, 1), date(2026, 6, 10), roles=frozenset({"qualifica_speciale"})
    )
    result = run_proration(request, ccnl, RunKind.REGULAR, WorkerCategory.OPERAIO)

    assert result.paid_until == date(2026, 6, 15)
    assert result.notice is None
    assert result.inputs()["paid_until"] == "2026-06-15"
    assert result.issue() is None


def test_ordinary_chemical_worker_does_not_get_office_probation_pay() -> None:
    """Chemical probation clause is for office or special workers only.

    An ordinary operaio ending June 10 has no extension to June 15 and
    therefore retains only the ten employed days of the month.
    """
    request = _request(date(2026, 5, 1), date(2026, 6, 10))
    result = run_proration(
        request,
        load_ccnl("chimica-farmaceutica-federchimica"),
        RunKind.REGULAR,
        WorkerCategory.OPERAIO,
    )

    assert result.paid_until is None
    assert result.notice is None
    assert result.issue() is None
    assert all("probation_exit" not in name for name, _ in result.rules)


def test_extra_service_uses_the_beach_rate_and_four_hour_minimum() -> None:
    """FIPE art. 164 cc. 3-4: four hours at 16.74 raised by 20% is 80.35.

    Three hours worked count as four; the seaside extra's four hours at
    16.74 EUR each rise by one fifth, rounded only at the end.
    """
    request = _request(
        date(2025, 1, 1),
        roles=frozenset({"extra"}),
        employer=SimpleNamespace(subsector="stabilimenti_balneari"),
        ordinary_hours_worked=ContributableHours(Decimal(3), (Decimal(3),)),
        hourly_pay_elements=Decimal(0),
        events=(),
        weekly_hours=None,
        full_time_weekly_hours=None,
        paid_holiday_days=None,
    )
    result = run_proration(
        request, load_ccnl("pubblici-esercizi-fipe-angem"), RunKind.REGULAR
    )

    assert result.hourly is not None
    assert result.hourly.hours == Decimal(4)
    assert result.hourly.rate == Decimal("20.088")
    assert result.issue() is None
    assert result.rules[-2][0] == (
        "ccnl/pubblici-esercizi-fipe-angem:hourly_pay.subsector_rise"
    )


def test_home_worker_is_paid_by_tariff_instead_of_a_table() -> None:
    """Home-work tariff pays 1,000 EUR for the March work, not 2,600 table.

    D.Lgs. 81/2015 art. 7 proportionate pay uses the contract's piecework
    tariff for an operaio at home, rather than the ordinary month of the table.
    """
    request = _request(
        date(2025, 1, 1),
        period_id=SimpleNamespace(year=2026, month=3),
        roles=frozenset({"lavorante_a_domicilio"}),
        home_work=HomeWorkFacts(Decimal(1000)),
    )
    result = run_proration(
        request,
        load_ccnl("comunicazione-artigianato-confartigianato"),
        RunKind.REGULAR,
        WorkerCategory.OPERAIO,
    )
    assert result.hourly is not None
    assert result.hourly.by_piece
    assert result.rules[0][0].endswith(":home_work")
    assert result.apply(_CHAIN).base == Decimal(1000)


def test_porter_hired_midmonth_counts_only_employed_hours() -> None:
    """Porters' calendar-hours clause counts June 16-30, not June 1-30.

    At 40 weekly hours the eleven weekdays from Tuesday June 16 to
    Tuesday June 30 contain 88 hours rather than the whole month's 176.
    """
    request = _request(
        date(2026, 6, 16),
        level_code="B1",
        employer=SimpleNamespace(options=(), patron_saint_day=None, subsector=None),
        ordinary_hours_worked=None,
    )
    result = run_proration(
        request, load_ccnl("portieri-fabbricati-confedilizia"), RunKind.REGULAR
    )
    assert result.span == (date(2026, 6, 16), date(2026, 6, 30))
    assert result.hourly is not None
    assert result.hourly.hours == Decimal(88)
    issue = result.issue()
    assert issue is not None
    assert issue.code == "hourly_pay_hours_counted"


def test_office_worker_cannot_claim_home_work_tariff() -> None:
    """The home-work clause pays the operai, not office staff, by the piece.

    Stating 1,000 EUR of piecework for an impiegato in March is invalid;
    it cannot replace the 2,600 EUR monthly table pay.
    """
    request = _request(
        date(2025, 1, 1),
        period_id=SimpleNamespace(year=2026, month=3),
        roles=frozenset({"lavorante_a_domicilio"}),
        home_work=HomeWorkFacts(Decimal(1000)),
    )
    with pytest.raises(InvalidInputError, match="operai"):
        run_proration(
            request,
            load_ccnl("comunicazione-artigianato-confartigianato"),
            RunKind.REGULAR,
            WorkerCategory.IMPIEGATO,
        )


def test_chemical_partial_month_deducts_instead_of_adds_hours() -> None:
    """Chemical art. 16 point 1 b: deduct 80 missed March hours at 1/175.

    March 1-15 has ten weekdays; at eight hours each, 1,750 EUR minus
    80 times 10 EUR is 950 EUR, not pay for the remaining 88 hours.
    """
    request = _request(date(2026, 3, 16), period_id=SimpleNamespace(year=2026, month=3))
    result = run_proration(
        request, load_ccnl("chimica-farmaceutica-federchimica"), RunKind.REGULAR
    )
    chain = MonthlyPayChain(base=Decimal(1750), seniority=Decimal(0), allowances=())

    assert result.span == (date(2026, 3, 16), date(2026, 3, 31))
    assert result.inputs()["hours_deducted"] == Decimal(80)
    assert result.apply(chain).base == Decimal(950)
    assert result.issue() is None


def test_duties_clause_stays_on_the_monthly_pay_decision() -> None:
    """Informatica PMI higher duties clause is cited on March 31 duties.

    A full March employed from January 2025 still pays its whole 2,600 EUR;
    the duties clause must accompany the decision even when no days are lost.
    """
    ccnl = load_ccnl("informatica-pmi-unimatica")
    request = _request(
        date(2025, 1, 1),
        period_id=SimpleNamespace(year=2026, month=3),
        higher_duties=(HigherDuties("5", date(2026, 3, 31)),),
        level_code="6",
    )
    result = run_proration(request, ccnl, RunKind.REGULAR, WorkerCategory.IMPIEGATO)

    assert result.apply(_CHAIN).base == Decimal(2600)
    assert [name for name, _ in result.rules] == [
        "ccnl/informatica-pmi-unimatica:work_rules.higher_duties"
    ]
    assert result.issue() is None
