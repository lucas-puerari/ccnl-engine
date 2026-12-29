"""Logistica: the clauses that leave the pay of a driver as the general one.

Testo unico of 25 September 2025 (PDF 99d743d09249).  C3 in June 2026 is
1,971.61 of minimo, 50.00 of EPA and 10.04 of EDR; an increment is 24.79.

- art. 56 c. 19 (p. 71): part time "riproporzionata in funzione della ridotta
  durata": 20 of 39 hours are 1,011.08, 25.64 and 5.15, an increment 12.71;
- c. 28 (p. 72), art. 55 c. 19 (p. 69) and art. 42 c. 9 (p. 60): the full-time
  service, the fixed term and the work for the outgoing contractor count whole;
- art. 55 c. 14 (p. 68): a fixed-term worker has the pay, the ferie and the
  extra months of a permanent one, for the time worked;
- art. 11 bis (p. 33) and 11 quinquies (p. 36): 47 and 42 hours of ordinary
  work.  The hour stays 1/168: with an increment, ten hours of overtime at C3
  are 2,046.40 / 168 x 10 = 121.81, and 36.54 of premium;
- art. 57 c. 13 (p. 73): an apprentice is ill under art. 63.  In the first
  year E2 has 90% of 1,916.91 and 30.00 of EPA, 1,755.22: three waiting days
  are 239.35;
- art. 55 c. 15 (p. 69): the sickness of a fixed-term worker "rapportato in
  funzione della durata", with no scale: paid as a permanent one's.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.events import (
    InpsSicknessBase,
    OvertimeEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_DRIVERS = "logistica-trasporto-confetra-viaggiante"
_STAFF = "logistica-trasporto-confetra"
_HIRED = date(2024, 1, 1)
_EMPLOYER = EmployerProfile(headcount=Headcount(20), legacy_section_applicable=False)


def _run(
    *events: WorkEvent,
    ccnl_id: str = _DRIVERS,
    level: str = "C3",
    month: int = 6,
    contract: Permanent | FixedTerm | Apprentice | None = None,
    period: EmploymentPeriod | None = None,
    since: date | None = None,
    hours: tuple[int, int] | None = None,
) -> PeriodResult:
    period = period or EmploymentPeriod(_HIRED, None)
    week = [WeeklyHours(Decimal(h)) for h in hours or ()]
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=contract or Permanent(),
                employment_period=period,
                seniority=SeniorityFact.since(
                    since or period.started_on, SenioritySource.EMPLOYER_RECORDS
                ),
                roles=frozenset(),
                weekly_hours=week[0] if week else None,
                full_time_weekly_hours=week[1] if week else None,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=_EMPLOYER,
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026),
        )
    )


def _pay(result: PeriodResult) -> list[str]:
    """Return the minimo, the increments and the elements of the month.

    Returns:
        Their amounts, in the order of the payslip.
    """
    names = ("base_salary", "seniority", "allowance")
    return [str(i.amount) for i in result.pay_items if i.item_id.startswith(names)]


def _event(result: PeriodResult) -> dict[str, str]:
    """Return the amounts of the first event by the end of their identifier.

    Returns:
        ``evt0`` for the event itself, ``crnz`` and ``intg`` for a sickness.
    """
    return {
        i.item_id.rsplit("_", 1)[1]: str(i.amount)
        for i in result.pay_items
        if "_evt0" in i.item_id
    }


def _ill(first: date, last: date, base: str) -> SicknessEpisode:
    return SicknessEpisode(
        "S1",
        first,
        last,
        inps_base=InpsSicknessBase(Decimal(base), Decimal(0), paid_days=26),
        hospital_stays=(),
        serious_illness=False,
        short_absence_exempt=False,
    )


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_pay_of_a_part_time_driver() -> None:
    """20 of 39 hours."""
    assert _pay(_run()) == ["1971.61", "24.79", "50.00", "10.04"]
    half = _pay(_run(hours=(20, 39)))
    assert half == ["1011.08", "12.71", "25.64", "5.15"]


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_service_of_a_part_time_driver() -> None:
    """Two years, whatever their hours: one increment, for the hours of now."""
    assert _pay(_run(hours=(20, 39)))[1] == "12.71"
    assert _pay(_run(hours=(39, 39)))[1] == "24.79"


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_service_that_counts() -> None:
    """Hired in 2026 after four years of a fixed term, or with a contractor."""
    period = EmploymentPeriod(date(2026, 1, 1), None)
    assert _pay(_run(period=period)) == ["1971.61", "50.00", "10.04"]
    assert _pay(_run(period=period, since=date(2022, 1, 1)))[1] == "49.58"


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_fixed_term_driver_has_the_same_pay() -> None:
    """The month, the ferie and the permits of a permanent driver."""
    term = _run(
        contract=FixedTerm(), period=EmploymentPeriod(_HIRED, date(2026, 9, 30))
    )
    permanent = _run()
    assert _pay(term) == _pay(permanent)
    assert term.period_gross == permanent.period_gross
    leave = [r.closing_state.accrual.leave.balances for r in (term, permanent)]
    assert leave[0] == leave[1]


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_week_of_the_discontinuous_work() -> None:
    """47 hours at C3 and 42 at G1: the month and the hour do not change."""
    ten = OvertimeEvent(date(2026, 6, 9), Decimal(10))
    for level, hours in (("C3", 47), ("G1", 42)):
        longer = _run(ten, level=level, hours=(hours, hours))
        usual = _run(ten, level=level)
        assert longer.period_gross == usual.period_gross
    assert _run(ten).period_gross - _run().period_gross == Decimal("158.35")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_sickness_of_an_apprentice_driver() -> None:
    """Three waiting days on the 1,755.22 of the apprentice."""
    result = _run(
        _ill(date(2026, 10, 5), date(2026, 10, 14), "1800"),
        level="E2",
        month=10,
        contract=Apprentice(months_elapsed=5, track="drivers_a_f"),
        period=EmploymentPeriod(date(2026, 5, 1), None),
    )
    assert _event(result)["crnz"] == "239.35"
    assert Decimal(_event(result)["intg"]) > 0


def _june_ill(ccnl_id: str, level: str, base: str) -> list[dict[str, str]]:
    """Pay the whole of June to a contract of six months and to a permanent one.

    Returns:
        The amounts of the sickness of each.
    """
    ill = _ill(date(2026, 6, 1), date(2026, 6, 30), base)
    hired = date(2026, 4, 1)
    term = _run(
        ill,
        ccnl_id=ccnl_id,
        level=level,
        contract=FixedTerm(),
        period=EmploymentPeriod(hired, date(2026, 9, 30)),
    )
    codes = {i.code for i in term.issues}
    assert "sickness_fixed_term_proportion" not in codes
    permanent = _run(
        ill, ccnl_id=ccnl_id, level=level, period=EmploymentPeriod(hired, None)
    )
    return [_event(term), _event(permanent)]


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_sickness_of_a_fixed_term_driver() -> None:
    """Three waiting days of 91.89 and a top-up to the last day of June."""
    term, permanent = _june_ill(_DRIVERS, "C3", "2021.61")
    assert term == permanent
    assert (term["crnz"], term["intg"]) == ("275.68", "670.77")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_sickness_of_a_fixed_term_operaio() -> None:
    """Three waiting days of 88.49 and a top-up to the last day of June."""
    term, permanent = _june_ill(_STAFF, "3", "1946.84")
    assert term == permanent
    assert (term["crnz"], term["intg"]) == ("265.48", "636.06")
