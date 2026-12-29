"""Informatica PMI (Unimatica): the premiums of the shifts in the normal pay.

CCNL of 12 April 2006, art. 103 (p. 175), art. 114 of the printed edition of 2021 (p.
174): "Le maggiorazioni per lavori a turno, salvo i casi in cui le stesse siano state
corrisposte per prestazioni occasionali, verranno computate sui vari istituti
contrattuali come segue: - 13ma mensilità o gratifica natalizia: in base alla media
maturata nell'anno".

Art. 104 (art. 115 of the print): "Ai fini del presente CCNL, si intende: [...] per
normale retribuzione, la somma di quanto compete al lavoratore quale corrispettivo in
via ordinaria (compresi [...] maggiorazioni per prestazioni non occasionali in turni
di 8 ore consecutive etc.".  Art. 70 (p. 114): the sickness to "il 100% della normale
retribuzione giornaliera di fatto netta (escluso l'eventuale compenso per lavoro
straordinario)"; art. 71 (p. 115) the injury to that of the "retribuzione giornaliera
normale di fatto"; art. 53 the maternity to "retribuzione intera"; art. 76 a holiday
on a Sunday to 1/26 of the "normale retribuzione mensile".

Level 5 in 2026: 2,065.18, and 40.29 of three scatti: 2,105.47, over 169 an hour of
12.4584.  Eight night shifts of eight hours a month at 24% are 23.92 each, 191.36 a
month.  The thirteenth of a whole year is 2,296.83, that of six months 1,148.42; the
TFR and the INPS of the worker hold them: 2,296.83 / 13.5 less the 0.5% of L.
297/1982, 170.136 - 11.484, are 158.65.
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    NightShiftEvent,
    NoticeIndemnityEvent,
    PaternityLeaveEvent,
    ShiftWorkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.working_time.event_kinds import ShiftKind
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.inputs import WorkerCategory
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_HIRED = date(2020, 1, 1)
_AVERAGE = Decimal("191.36")
_ITEM = "allowance_shift_premium_average"
_RATEI = "extra_month_thirteenth"
_UNKNOWN = "shift_premium_average_unknown"
_NIGHTS = ShiftWorkEvent(date(2026, 6, 15), hours=Decimal(64), kind=ShiftKind.NIGHT)


def _run(
    run: PayrollRun,
    average: Decimal | None,
    *events: WorkEvent,
    category: WorkerCategory = IMPIEGATO,
    ended: date | None = None,
    cause: TerminationCause = TerminationCause.RESIGNATION,
    weekly_shifts: int | None = None,
    qualifying_shifts: bool | None = None,
    ccnl: str = "informatica-pmi-unimatica",
    level: str = "5",
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=Permanent(),
                category=category,
                roles=frozenset(),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    ended,
                    cause if ended else None,
                    just_cause=False if ended else None,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                weekly_shifts=weekly_shifts,
                qualifying_shifts=qualifying_shifts,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events, shift_premium_average=average),
            opening_state=PeriodState.zero(),
        )
    )


_THIRTEENTH = PayrollRun.thirteenth(2026, 12)
_JUNE = PayrollRun.regular(2026, 6)


def _paid(result: PeriodResult, item: str) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith(item)), Decimal(0)
    )


@pytest.mark.parametrize("category", [IMPIEGATO, OPERAIO])
def test_the_thirteenth_holds_the_average_of_the_year(category: WorkerCategory) -> None:
    """191.36 more, in the TFR of the thirteenth too."""
    without = _run(_THIRTEENTH, Decimal(0), category=category)
    found = _run(_THIRTEENTH, _AVERAGE, category=category)

    assert _paid(without, _ITEM) == 0
    assert _paid(found, _ITEM) == _AVERAGE
    assert _paid(found, "tfr") == Decimal("158.65")


def test_the_end_of_the_employment_pays_the_twelfths() -> None:
    """Out on 30 June: six twelfths of the average, 95.68."""
    end = date(2026, 6, 30)
    found = _run(_JUNE, _AVERAGE, ended=end)
    without = _run(_JUNE, Decimal(0), ended=end)

    assert _paid(found, _RATEI) - _paid(without, _RATEI) == Decimal("95.68")


_MARCH = PayrollRun.regular(2026, 3)
_FIRST, _LAST = date(2026, 3, 2), date(2026, 3, 31)
#: The absences of a month, paid on the average.
AWAY = (
    SicknessEpisode(
        "ill",
        _FIRST,
        _LAST,
        hospital_stays=(),
        serious_illness=False,
        excluded_comporto_days=(),
    ),
    WorkInjuryEvent(_FIRST, _LAST),
    MaternityLeaveEvent(date(2026, 2, 1), date(2026, 6, 30)),
)


@pytest.mark.parametrize("category", [IMPIEGATO, OPERAIO])
@pytest.mark.parametrize(
    ("away", "more"),
    [
        pytest.param(AWAY[0], "191.36", id="sickness"),
        pytest.param(AWAY[1], "185.48", id="injury"),
        pytest.param(AWAY[2], "191.36", id="maternity"),
    ],
)
def test_an_absence_is_paid_on_the_average(
    away: WorkEvent, more: str, category: WorkerCategory
) -> None:
    """A month away, 191.36 more to the worker and in the TFR of the month.

    The day of the injury is paid as work and its shift as such: 21 days of 7.8 hours
    out of 169 are away, 185.48.  The TFR holds the average of the days away (art.
    2120 c. 3 c.c.).
    """
    found = _run(_MARCH, _AVERAGE, away, category=category)
    without = _run(_MARCH, Decimal(0), away, category=category)

    assert found.period_gross - without.period_gross == Decimal(more)
    inps = _paid(found, "inps_employee") - _paid(without, "inps_employee")
    ivs = Decimal(more) / Decimal("13.5")
    tfr = _paid(found, "tfr") - _paid(without, "tfr")
    assert inps > 0
    assert ivs - Decimal(more) / 200 - Decimal("0.02") <= tfr <= ivs


_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
#: Five working days away, and whether they are paid on the average.
FIVE_DAYS = (
    pytest.param(
        SicknessEpisode(
            "ill",
            _WEEK[0],
            _WEEK[4],
            hospital_stays=(),
            serious_illness=False,
            excluded_comporto_days=(),
        ),
        "60.00",
        id="sickness",
    ),
    pytest.param(WorkInjuryEvent(date(2026, 3, 1), _WEEK[4]), "60.00", id="injury"),
    pytest.param(MaternityLeaveEvent(_WEEK[0], _WEEK[4]), "60.00", id="maternity"),
    pytest.param(PaternityLeaveEvent(_WEEK), "0", id="paternity"),
    pytest.param(GenderViolenceLeaveEvent(_WEEK), "60.00", id="violence"),
)


@pytest.mark.parametrize("category", [IMPIEGATO, OPERAIO])
@pytest.mark.parametrize(("away", "paid"), FIVE_DAYS)
def test_the_days_away_enter_the_tfr_base_once(
    away: WorkEvent, paid: str, category: WorkerCategory
) -> None:
    """260 a month, from Monday 2 to Friday 6 March: 5 x 7.8 of 169 hours, 60.00.

    The part of the month the days take off, and what the run pays for them: 120.00
    would be the same days added by two paths, 50.00 a day of 1/26 the pay is not of.
    INPS alone pays the paternity, on the pay of the month before.
    """

    def month(average: str) -> tuple[Decimal, Decimal]:
        found = _run(_MARCH, Decimal(average), away, category=category)
        (decision,) = (d for d in found.decisions if d.capability == "tfr")
        return Decimal(str(decision.inputs["base"])), found.period_gross

    assert month("260")[0] - month("0")[0] == Decimal("60.00")
    assert month("260")[1] - month("0")[1] == Decimal(paid)


@pytest.mark.parametrize(
    ("category", "paid", "more"),
    [(IMPIEGATO, "3732.35", "310.96"), (OPERAIO, "1148.42", "95.68")],
)
def test_the_notice_holds_the_average(
    category: WorkerCategory, paid: str, more: str
) -> None:
    """45 days with the thirteenth of an impiegato, half a month of an operaio."""
    end = date(2026, 6, 30)

    def indemnity(average: Decimal) -> Decimal:
        found = _run(
            _JUNE,
            average,
            NoticeIndemnityEvent(end),
            category=category,
            ended=end,
            cause=TerminationCause.DISMISSAL,
        )
        return _paid(found, "2026-06-regular_evt0")

    assert indemnity(_AVERAGE) == Decimal(paid)
    assert indemnity(_AVERAGE) - indemnity(Decimal(0)) == Decimal(more)


def test_the_residual_leave_holds_the_average() -> None:
    """Out on 30 June: 7.36 more for each of the days of ferie left."""
    end = date(2026, 6, 30)
    found = _run(_JUNE, _AVERAGE, ended=end)

    assert _paid(found, "leave_ferie") == Decimal("198.76")
    assert _paid(_run(_JUNE, Decimal(0), ended=end), "leave_ferie") == Decimal("182.20")


def test_a_holiday_on_a_sunday_holds_the_average() -> None:
    """Two on 1 November 2026, that of the 4th too: 191.36 / 26 = 7.36 each."""
    november = PayrollRun.regular(2026, 11)
    found = _run(november, _AVERAGE)
    without = _run(november, Decimal(0))

    more = _paid(found, "sunday_holiday") - _paid(without, "sunday_holiday")
    assert more == Decimal("14.72")


def test_a_month_of_work_pays_the_shifts_as_such() -> None:
    """A month with nothing paid on the average is the same with it."""
    may = PayrollRun.regular(2026, 5)

    assert _run(may, _AVERAGE).pay_items == _run(may, Decimal(0)).pay_items


@pytest.mark.parametrize(
    ("weekly_shifts", "qualifying"), [(10, None), (None, True), (18, True)]
)
def test_a_worker_on_shifts_states_the_average(
    weekly_shifts: int | None, qualifying: bool | None
) -> None:
    """The run of the thirteenth says what is missing; zero answers it."""

    def codes(average: Decimal | None) -> set[str]:
        found = _run(
            _THIRTEENTH,
            average,
            weekly_shifts=weekly_shifts,
            qualifying_shifts=qualifying,
        )
        return {issue.code for issue in found.issues}

    assert _UNKNOWN in codes(None)
    assert _UNKNOWN not in codes(Decimal(0))


@pytest.mark.parametrize(
    "away",
    [*AWAY, PaternityLeaveEvent(_WEEK)],
    ids=["sickness", "injury", "maternity", "paternity"],
)
def test_a_worker_on_shifts_who_is_away_states_the_average(away: WorkEvent) -> None:
    """Never a lower pay in silence: a blocker names the missing average."""

    def missing(average: Decimal | None, *events: WorkEvent) -> set[str | None]:
        found = _run(_MARCH, average, *events, weekly_shifts=10)
        return {blocker.detail for blocker in found.blockers}

    assert "shift_premium_average" in missing(None, away)
    assert "shift_premium_average" not in missing(Decimal(0), away)
    assert "shift_premium_average" not in missing(None)


@pytest.mark.parametrize(
    ("event", "asked"),
    [
        pytest.param(_NIGHTS, True, id="a-shift"),
        pytest.param(
            ShiftWorkEvent(
                date(2026, 6, 15),
                hours=Decimal(8),
                kind=ShiftKind.NIGHT,
                regular=False,
            ),
            False,
            id="an-occasional-shift",
        ),
        pytest.param(
            NightShiftEvent(date(2026, 6, 15), hours=Decimal(8)), False, id="a-night"
        ),
    ],
)
def test_a_shift_of_the_last_month_asks_the_average(
    event: WorkEvent, asked: bool
) -> None:
    """The ratei at the end; an occasional shift counts nowhere else."""
    found = _run(_JUNE, None, event, ended=date(2026, 6, 30))

    assert (_UNKNOWN in {issue.code for issue in found.issues}) is asked


def test_a_ccnl_without_the_clause_rejects_an_average() -> None:
    """Commercio has no such rule."""
    with pytest.raises(InvalidInputError, match="no clause that puts the average"):
        _run(_THIRTEENTH, _AVERAGE, ccnl="commercio-confcommercio", level="4")
