"""The monthly minimum of a worker paid by commission who is away.

Commercio art. 221 (2026 text, PDF p. 231), DMO art. 201 c. 2 (PDF p. 59) and
Confesercenti art. 221 (2026 text, p. 152): the month pays "una somma pari al minimo
[...] tutte le volte che tale minimo, tra stipendio e provvigione, non sia raggiunto".
A day away paid on the average commissions counts towards it; a day whose pay holds
none does not.

Fourth level, March 2026, by hand: minimum 1,257.46 x 1.05 = 1,320.33; fixed part
1,000, no sales, so 320.33 is due.  With contingenza 524.22 and two scatti of 20.66 the
month is 1,885.87.  Average commissions 500, 19.23 a day over 26.

- Three waiting days nobody pays (fifth event of the year): the minimum stays 320.33
  and the month is 1,885.87 x 23 / 26 = 1,668.27.
- Comporto over on 15 March, away to the 20th, no base for INPS: the twelve weekdays
  to the 14th count, 320.33 - 500 x 12 / 26 = 89.56.  On a base, which holds the
  commissions, the five to the 20th count too: 326.92, nothing is due.
- The sixteenth to the last day of the first five months of maternity, and the days of
  an injury within the 180 of the top-up, are the same twelve.
- Six days of sickness at 75% count whole: 320.33 - 115.38 = 204.95.

Art. 2120 c. 3 c.c. puts the average of every day in the TFR base, so there the
minimum is reduced by all of them, whatever their pay holds.  Up to 320.33 of average
the base stays 1,885.87; seventeen days, 326.92, make it 1,565.54 + 326.92 = 1,892.46.
"""

from __future__ import annotations

from dataclasses import replace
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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_ENGINE = PayrollEngine.bundled()
_HIRED = date(2020, 1, 1)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_BASE = InpsSicknessBase(Decimal(2000), Decimal(0))
_LEVELS = {
    "commercio-confcommercio": "4",
    "dmo-federdistribuzione": "IV",
    "terziario-confesercenti": "IV",
}
_EVERY = [
    pytest.param(ccnl, marks=pytest.mark.census(ccnl), id=ccnl)
    for ccnl in (
        "commercio-confcommercio",
        "dmo-federdistribuzione",
        "terziario-confesercenti",
    )
]
_FOUR_EVENTS = tuple(
    SicknessEpisode(f"e{day.isoformat()}", day, day, short_absence_exempt=False)
    for day in (
        date(2026, 1, 8),
        date(2026, 1, 20),
        date(2026, 2, 3),
        date(2026, 2, 17),
    )
)
_UNPAID = SicknessEpisode("w", _WEEK[0], _WEEK[2], short_absence_exempt=False)
_LONG = SicknessEpisode("c", date(2025, 9, 17), date(2026, 3, 20))
_THREE_QUARTERS = SicknessEpisode("p", date(2026, 2, 20), date(2026, 3, 7))
_MATERNITY = MaternityLeaveEvent(date(2025, 10, 16), date(2026, 3, 20))
_PATERNITY = PaternityLeaveEvent(_WEEK)


def _run(
    ccnl: str, *events: WorkEvent, earlier: tuple[SicknessEpisode, ...] = ()
) -> PeriodResult:
    state = PeriodState.zero()
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            opening_state=replace(
                state, accrual=replace(state.accrual, sickness_episodes=earlier)
            ),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=_LEVELS[ccnl],
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=events,
                commission=CommissionFacts(
                    fixed_part=Decimal(1000), twelve_month_average=Decimal(500)
                ),
            ),
        )
    )


def _minimum(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if "commission_guarantee" in i.item_id),
        Decimal(0),
    )


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(decision.inputs["base"]))


@pytest.mark.parametrize("ccnl", _EVERY)
def test_the_unpaid_waiting_days_do_not_count_towards_the_minimum(ccnl: str) -> None:
    """The minimum of an unpaid absence, and 23 days of 26 of the month."""
    result = _run(ccnl, _UNPAID, earlier=_FOUR_EVENTS)
    absent = _run(ccnl, AbsenceEvent(_WEEK[0], Decimal(24)))
    (deduction,) = (i for i in result.pay_items if i.kind == "absence_deduction")

    assert _minimum(result) == _minimum(absent) == Decimal("320.33")
    assert result.period_gross - deduction.amount == Decimal("1668.27")
    assert _tfr_base(result) == Decimal("1885.87")


@pytest.mark.census("commercio-confcommercio")
def test_the_events_of_the_run_are_counted_in_their_order() -> None:
    """The fourth event is paid and counts, 57.69; the fifth is not paid."""
    fourth = replace(_UNPAID, episode_id="v")
    fifth = SicknessEpisode(
        "w", date(2026, 3, 16), date(2026, 3, 18), short_absence_exempt=False
    )
    result = _run("commercio-confcommercio", fourth, fifth, earlier=_FOUR_EVENTS[:3])

    assert _minimum(result) == Decimal("262.64")


@pytest.mark.parametrize("ccnl", _EVERY)
@pytest.mark.parametrize(
    ("event", "minimum", "base"),
    [
        (_LONG, "89.56", "1892.46"),
        (replace(_LONG, inps_base=_BASE), "0", "1892.46"),
        (
            SicknessEpisode("p", date(2026, 2, 20), date(2026, 3, 7)),
            "204.95",
            "1885.87",
        ),
        (_MATERNITY, "89.56", "1892.46"),
        (replace(_MATERNITY, maternity_base_pay=_BASE), "0", "1892.46"),
        (_PATERNITY, "320.33", "1885.87"),
        (replace(_PATERNITY, paternity_base_pay=_BASE), "224.18", "1885.87"),
    ],
    ids=[
        "past-the-comporto",
        "past-the-comporto-on-a-base",
        "three-quarters",
        "maternity-past-five-months",
        "maternity-past-five-months-on-a-base",
        "paternity",
        "paternity-on-a-base",
    ],
)
def test_the_days_paid_without_commissions_do_not_count(
    ccnl: str, event: WorkEvent, minimum: str, base: str
) -> None:
    """The TFR base is the same with and without a base for INPS."""
    result = _run(ccnl, event)

    assert _minimum(result) == Decimal(minimum)
    assert _tfr_base(result) == Decimal(base)


@pytest.mark.parametrize("ccnl", _EVERY[:2])
def test_the_injury_past_its_top_up_does_not_count(ccnl: str) -> None:
    """INAIL alone pays from the 180th day, 16 March: twelve days count."""
    injury = WorkInjuryEvent(date(2025, 9, 17), date(2026, 3, 20))

    assert _minimum(_run(ccnl, injury)) == Decimal("89.56")
