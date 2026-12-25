"""Informatica PMI (Unimatica): the premiums of the shifts in the thirteenth.

CCNL of 12 April 2006, art. 103 (p. 175), art. 114 of the printed edition of 2021 (p.
174): "Le maggiorazioni per lavori a turno, salvo i casi in cui le stesse siano state
corrisposte per prestazioni occasionali, verranno computate sui vari istituti
contrattuali come segue: - 13ma mensilità o gratifica natalizia: in base alla media
maturata nell'anno".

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

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.events import NightShiftEvent, ShiftWorkEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from ccnl_engine.run.models import PayrollRun
from ccnl_engine.working_time.event_kinds import ShiftKind
from tests.knowledge.ccnl_engine.federmeccanica_cases import IMPIEGATO, OPERAIO

if TYPE_CHECKING:
    from ccnl_engine.events import WorkEvent
    from ccnl_engine.inputs import WorkerCategory
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_HIRED = date(2020, 1, 1)
_AVERAGE = Decimal("191.36")
_ITEM = "allowance_shift_premium_average"
_RATEI = "extra_month_thirteenth"
_UNKNOWN = "thirteenth_shift_average_unknown"
_NIGHTS = ShiftWorkEvent(date(2026, 6, 15), hours=Decimal(64), kind=ShiftKind.NIGHT)


def _run(
    run: PayrollRun,
    average: Decimal | None,
    *events: WorkEvent,
    category: WorkerCategory = IMPIEGATO,
    ended: date | None = None,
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
                    _HIRED, ended, TerminationCause.RESIGNATION if ended else None
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                weekly_shifts=weekly_shifts,
                qualifying_shifts=qualifying_shifts,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events, thirteenth_shift_average=average),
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


def test_a_month_of_work_pays_the_shifts_as_such() -> None:
    """The average is of the thirteenth alone."""
    found = _run(PayrollRun.regular(2026, 5), _AVERAGE)

    assert _paid(found, _ITEM) == 0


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
