"""An unpaid leave across two months, then the end of the employment.

Commercio 4th level, hired on 1 January 2026, monthly pay 1,783.75
(paga base 1,257.46, contingenza 524.22, terzo elemento 2.07: Ipotesi di
accordo 22 marzo 2024 pp. 64-65, Testo Unico 30 luglio 2019 art. 199).
Aspettativa non retribuita from Thursday 12 February to Wednesday 18 March
2026, stated on each month's run for its own days, which suspends the
employment; the worker resigns on 31 May.

- Each month deducts its working days at the daily quota of the bundle's
  absence rule, 1/26 of the month (Monday to Saturday): 12-28 February
  holds 15 such days, 1-18 March 15 as well (Sundays 1, 8 and 15 out).
  15 x 1,783.75 / 26 = 1,029.09 a month.
- A month counts for the ratei only when 15 or more of its days are not
  suspended ("computandosi come mese intero le frazioni di mese superiori
  o uguali a 15 giorni", Testo Unico art. 204): February keeps 11 days
  (1-11), March 13 (19-31), so neither counts.  January, April and May do:
  3 twelfths.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from functools import cache

from ccnl_engine import CompetenceYearResult, PayrollEngine, PeriodResult
from ccnl_engine.events import AbsenceEvent
from ccnl_engine.inputs import EmploymentPeriod, NaspiCase, TerminationCause
from tests.knowledge.ccnl_engine.builders_configuration import (
    HIRED,
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_D = Decimal
_MONTHLY = {
    "base_salary": _D("1257.46"),
    "allowance_CONTINGENZA_EDR": _D("524.22"),
    "allowance_TERZO_ELEMENTO_NAZIONALE": _D("2.07"),
}
_MONTH = sum(_MONTHLY.values(), _D(0))


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(_D("0.01"), rounding=ROUND_HALF_UP)


def _leave(first: date, last: date, working_days: int) -> AbsenceEvent:
    return AbsenceEvent(
        first,
        _D(8),
        end_date=last,
        suspends_accrual=True,
        no_pay_due=True,
        working_days=working_days,
    )


@cache
def _year() -> CompetenceYearResult:
    resigned = EmploymentPeriod(
        HIRED,
        date(2026, 5, 31),
        TerminationCause.RESIGNATION,
        just_cause=False,
        naspi_case=NaspiCase.ORDINARY,
    )
    february = replace(
        RESIDENT_ALGHERO, events=(_leave(date(2026, 2, 12), date(2026, 2, 28), 15),)
    )
    march = replace(
        RESIDENT_ALGHERO, events=(_leave(date(2026, 3, 1), date(2026, 3, 18), 15),)
    )
    return _ENGINE.calculate_competence_year(
        year(commercio_l4(resigned), periods={2: february, 3: march})
    )


def _run(run_id: str) -> PeriodResult:
    (found,) = (r for r in _year().period_results if r.run and r.run.run_id == run_id)
    return found


def _amount(result: PeriodResult, stem: str) -> Decimal:
    run_id = result.run.run_id if result.run else ""
    (found,) = (i.amount for i in result.pay_items if i.item_id == f"{stem}_{run_id}")
    return found


def test_each_month_deducts_its_own_working_days() -> None:
    """15 x 1,783.75 / 26 = 1,029.09 in February and in March."""
    deduction = _cent(_MONTH * 15 / 26)
    assert deduction == _D("1029.09")

    for run_id in ("2026-02-regular", "2026-03-regular"):
        result = _run(run_id)
        assert _deduction(result) == deduction
        assert result.period_net < result.period_gross - deduction


def _deduction(result: PeriodResult) -> Decimal:
    (found,) = (i.amount for i in result.pay_items if i.kind == "absence_deduction")
    return found


def test_the_deduction_leaves_the_rest_of_the_month_in_the_inps_base() -> None:
    """1,783.75 - 1,029.09 = 754.66, the base 755 to the whole euro."""
    for run_id in ("2026-02-regular", "2026-03-regular"):
        result = _run(run_id)
        bases = {c.base for c in result.contribution_breakdown.components}
        assert bases == {(_MONTH - _cent(_MONTH * 15 / 26)).quantize(_D(1))}
        assert bases == {_D(755)}


def test_a_month_with_unpaid_days_leaves_the_inps_minimum_open() -> None:
    """The daily minimum of 58.13 (INPS circ. 6/2026) over 26 days is 1,511.38.

    A base of 755 is below it; how many days or weeks of the month carry
    the minimum once 15 days are unpaid (11 paid days, or the weeks they
    touch: up to 3 x 6 = 18 days in March, 1,046.34) the engine does not
    fix, so the contributions are undetermined: a blocker on the worker
    contribution, in both months.
    """
    for run_id in ("2026-02-regular", "2026-03-regular"):
        result = _run(run_id)
        assert not result.is_payable
        assert ("inps_minimum_base_undetermined", "inps_employee") in {
            (i.code, i.capability) for i in result.issues if i.blocks
        }


def test_the_months_around_the_leave_pay_in_full() -> None:
    """January and April: no deduction, the whole month, no blocker."""
    for run_id in ("2026-01-regular", "2026-04-regular"):
        result = _run(run_id)
        assert result.period_gross == _MONTH
        assert not [i for i in result.pay_items if i.kind == "absence_deduction"]
        assert result.blockers == ()


def test_the_last_run_pays_three_twelfths_of_each_extra_month() -> None:
    """January, April and May: each element x 3 / 12, rounded apart.

    314.37 + 131.06 + 0.52 = 445.95 for the tredicesima and for the
    quattordicesima (its window July 2025 to June 2026 holds the same three
    months of service), both on the May run: no extra-month run follows.
    """
    may = _run("2026-05-regular")

    rateo = sum((_cent(v * 3 / 12) for v in _MONTHLY.values()), _D(0))
    assert rateo == _D("445.95")
    assert _amount(may, "extra_month_thirteenth") == rateo
    assert _amount(may, "extra_month_fourteenth") == rateo
    assert [r.run.run_id for r in _year().period_results if r.run][-1] == (
        "2026-05-regular"
    )


def test_the_suspended_months_accrue_no_leave() -> None:
    """Ferie 26 days x 3 / 12 = 6.5 at 1/26: 445.94; ex festivita 32 h x 3 / 12.

    The ex festivita are paid by the hour, at 1/168 of the month: 8 h x
    1,783.75 / 168 = 84.94.  The settlement carries a non-final decision
    (``residual_leave_estimated``), so the run is not payable.
    """
    may = _run("2026-05-regular")

    assert _amount(may, "leave_ferie") == _cent(_MONTH * _D("6.5") / 26)
    assert _amount(may, "leave_ex_festivita") == _cent(_MONTH * 8 / 168)
    assert ("termination_residual_leave", "residual_leave_estimated") in {
        (b.feature, b.detail) for b in may.blockers
    }
