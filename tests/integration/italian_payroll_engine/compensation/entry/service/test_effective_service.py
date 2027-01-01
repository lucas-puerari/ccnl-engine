"""Months of effective service of an entry level (Portieri C4 1° impiego).

Tabella C note (PDF p. 11): the entry rate is due "per un periodo massimo di
12 mesi di effettivo servizio".  A worker hired on 1 August 2025 completes
them on 31 July 2026 when absent on no day: July 2026 pays 1290.52, August
1512.61.  Each day not of effective service moves the end one day later.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.compensation.entry.service.rules import (
    Absences,
    past_service,
    service_end,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    InpsBaseYtd,
    OpeningBalances,
    PeriodState,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.integration.italian_payroll_engine.withholding.builders import paid_before

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ENGINE = PayrollEngine.bundled()
_ENTRY, _C4 = Decimal("1290.52"), Decimal("1512.61")


def _days(first: date, count: int) -> tuple[date, ...]:
    return tuple(first + timedelta(days=n) for n in range(count))


def _absence(first: date, last: date, working_days: int) -> AbsenceEvent:
    return AbsenceEvent(
        event_date=first,
        end_date=last,
        hours=Decimal(8 * working_days),
        working_days=working_days,
        hourly_rate=Decimal(8),
    )


def _run(
    month: int,
    hired: date | None = date(2025, 8, 1),
    events: tuple[object, ...] = (),
    opening: PeriodState | None = None,
    level: str = "C4_PRIMO_IMPIEGO",
) -> PeriodResult:
    request = PeriodInput(
        run=PayrollRun.regular(2026, month),
        payment_date=date(2026, month, 27),
        employment=Employment(
            ccnl_id="portieri-fabbricati-confedilizia",
            level_code=level,
            seniority=SeniorityFact(
                0, hired or date(2025, 8, 1), SenioritySource.PAYSLIP
            ),
            contract_type=Permanent(),
            employment_period=None if hired is None else EmploymentPeriod(hired),
        ),
        employer=EmployerProfile(headcount=Headcount(1)),
        facts=PeriodFacts(events=events),  # type: ignore[arg-type]
    )
    return _ENGINE.calculate_period(
        request if opening is None else replace(request, opening_state=opening)
    )


def _base(result: PeriodResult) -> Decimal:
    (amount,) = (i.amount for i in result.pay_items if i.kind == "base_salary_earning")
    return amount


def test_twelve_months_from_the_hire_without_absence() -> None:
    """Hired 1 August 2025: July 2026 entry, August 2026 regular C4."""
    assert (_base(_run(7)), _base(_run(8))) == (_ENTRY, _C4)


def test_absence_of_the_run_moves_the_end_past_the_month() -> None:
    """Hired 25 August 2025, absent 3-12 August 2026: end 4 September."""
    hired = date(2025, 8, 25)
    absence = _absence(date(2026, 8, 3), date(2026, 8, 12), 8)
    assert _base(_run(8, hired)) == _C4
    assert _base(_run(8, hired, (absence,))) == _ENTRY


def test_a_run_on_the_entry_level_records_its_absences() -> None:
    """The February days and hours go into the closing state."""
    hours = AbsenceEvent(
        event_date=date(2026, 2, 20), hours=Decimal(2), hourly_rate=Decimal(8)
    )
    result = _run(2, events=(_absence(date(2026, 2, 2), date(2026, 2, 13), 10), hours))
    assert result.closing_state.accrual.entry_absence_days == _days(
        date(2026, 2, 2), 12
    )
    assert result.closing_state.accrual.entry_absence_hours == (
        (date(2026, 2, 20), Decimal(2)),
    )


def test_recorded_absences_move_a_later_run() -> None:
    """Unpaid 20 days in February and 20 in March: end 10 September 2026."""
    february = _run(2, events=(_absence(date(2026, 2, 2), date(2026, 2, 21), 14),))
    march = _run(
        3,
        events=(_absence(date(2026, 3, 2), date(2026, 3, 21), 14),),
        opening=february.closing_state,
    )
    april = _run(4, opening=march.closing_state)
    assert april.closing_state.accrual.entry_absence_days == (
        *_days(date(2026, 2, 2), 20),
        *_days(date(2026, 3, 2), 20),
    )
    assert _base(_run(8, opening=april.closing_state)) == _ENTRY
    assert _base(_run(9, opening=april.closing_state)) == _C4


def test_a_run_past_the_entry_level_records_nothing() -> None:
    """August pays C4: its absences are not recorded, the earlier kept."""
    opening = _run(7).closing_state
    absence = _absence(date(2026, 8, 17), date(2026, 8, 18), 2)
    result = _run(8, events=(absence,), opening=opening)
    assert result.closing_state.accrual.entry_absence_days == ()


def test_another_level_records_nothing() -> None:
    """Regular C4 counts no effective service."""
    absence = _absence(date(2026, 2, 2), date(2026, 2, 3), 2)
    result = _run(2, events=(absence,), level="C4")
    assert result.closing_state.accrual.entry_absence_days == ()


def test_imported_history_moves_the_end() -> None:
    """An import of 40 absent days: end 10 September; its sickness moves nothing."""
    opening = _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            payments=paid_before(PayrollRun.regular(2026, 8)),
            sickness_episodes=(
                SicknessEpisode("a", date(2026, 2, 2), date(2026, 2, 21)),
            ),
            entry_absence_days=(
                *_days(date(2026, 4, 1), 20),
                *_days(date(2026, 3, 2), 20),
            ),
            inps_bases=(InpsBaseYtd(2026, other_employers=Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
        )
    )
    assert _base(_run(8, opening=opening)) == _ENTRY
    assert _base(_run(9, opening=opening)) == _C4


def test_hire_date_is_required() -> None:
    """Without the employment period the months cannot be counted."""
    with pytest.raises(InvalidInputError, match="months of effective service"):
        _run(7, hired=None)


def test_a_2026_hire_moves_to_c4_in_2027_across_the_tax_year() -> None:
    """Hired 1 March 2026, unpaid 20 days in May: C4 from March 2027.

    The competence year chains the absences of May into December; the
    closing of the tax year keeps them for January 2027, still entry.
    """
    hired = date(2026, 3, 1)
    year = _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="portieri-fabbricati-confedilizia",
                level_code="C4_PRIMO_IMPIEGO",
                seniority=SeniorityFact(0, hired, SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            periods={
                5: PeriodFacts(
                    events=(_absence(date(2026, 5, 4), date(2026, 5, 23), 14),)
                )
            },
            payment_day=27,
        )
    )
    closing = year.period_results[-1].closing_state
    assert closing.accrual.entry_absence_days == _days(date(2026, 5, 4), 20)
    opening = _ENGINE.close_tax_year(closing)
    assert opening.accrual.entry_absence_days == _days(date(2026, 5, 4), 20)
    assert service_end(
        hired, 12, Absences(frozenset(opening.accrual.entry_absence_days))
    ) == date(2027, 3, 21)
    assert (
        past_service(
            hired,
            12,
            Absences(frozenset(opening.accrual.entry_absence_days)),
            date(2027, 2, 1),
        )
        is False
    )
    january = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 1),
            payment_date=date(2027, 1, 27),
            employment=Employment(
                ccnl_id="portieri-fabbricati-confedilizia",
                level_code="C4_PRIMO_IMPIEGO",
                seniority=SeniorityFact(0, hired, SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            opening_state=opening,
        )
    )
    assert _base(january) == Decimal("1316.33")


def test_hours_of_the_run_move_the_end() -> None:
    """Hired 25 August 2025, 80 hours absent in August 2026: end 4 September."""
    hours = tuple(
        AbsenceEvent(
            event_date=date(2026, 8, day), hours=Decimal(8), hourly_rate=Decimal(8)
        )
        for day in range(3, 13)
    )
    assert _base(_run(8, date(2025, 8, 25), hours)) == _ENTRY


def test_sickness_does_not_move_the_end() -> None:
    """Hired 25 August 2025, sick 3-12 August 2026: C4 in August all the same.

    Maintainer decision of 2026-12-06: sickness is service (art. 2110 c. 3
    c.c.); an unpaid absence of the same days keeps the entry rate.
    """
    hired = date(2025, 8, 25)
    sick = SicknessEpisode("s", date(2026, 8, 3), date(2026, 8, 12))
    result = _run(8, hired, (sick,))
    assert _base(result) == _C4
    assert result.closing_state.accrual.entry_absence_days == ()
