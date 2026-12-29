"""What the run of an injury or a maternity leave reads of the event and the CCNL.

Each run is of 2026 and each amount by hand, from the monthly pay the bundle
gives: 1,509.81 for Autoscuole level 4, 1,656.98 for Metalmeccanica artigianato
level 4, 2,021.61 for the Logistica driver C3, 1,853.17 for Tessile level 3,
1,946.84 for Logistica level 3, 30.00 of them EPA.  A top-up on the net divides
what INPS pays by 1 - 9.49%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    InpsSicknessBase,
    MaternityLeaveEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_ALL_YEAR = (date(2026, 1, 9), date(2026, 12, 31))


def _run(
    event: WorkEvent,
    month: int,
    ccnl_id: str,
    level: str,
    category: WorkerCategory | None = _O,
    period: EmploymentPeriod | None = None,
    saint: str | None = None,
) -> PeriodResult:
    return commercio_run(
        event,
        month=month,
        ccnl_id=ccnl_id,
        level_code=level,
        category=category,
        employer=EmployerProfile(headcount=Headcount(20), patron_saint_day=saint),
        employment_period=period or EmploymentPeriod(date(2025, 1, 1), None),
    )


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


def _top_up(result: PeriodResult) -> Decimal:
    """Return the top-up of the event.

    Returns:
        The amount of its item, zero without one.
    """
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("evt0_intg")),
        Decimal(0),
    )


def _trial(until: date | None) -> PeriodResult:
    """Return June of a worker hired on 1 April and injured on the 10th.

    Returns:
        The run of the CCNL that treats an injury after the probation alone.
    """
    period = EmploymentPeriod(date(2026, 4, 1), None, probation_until=until)
    injury = WorkInjuryEvent(date(2026, 6, 10), date(2026, 6, 21))
    return _run(injury, 6, "autoscuole-unasca", "4", _I, period)


def test_inail_pays_a_worker_in_the_probation_itself() -> None:
    """14 to 21 June: 1,509.81 / 170 x 40 / 6 x 14 / 12 x 60% x 8 = 331.57."""
    code = "injury_indemnity_paid_by_inail"
    within, past = _trial(date(2026, 6, 30)), _trial(date(2026, 6, 9))
    (notice,) = (i for i in within.issues if i.code == code)

    assert "INAIL owes the worker 331.57 " in notice.message
    assert code not in _codes(past)


def test_a_probation_not_stated_is_asked() -> None:
    """Injured ten weeks after the hiring, in the longest probation of the law."""
    code = "injury_probation_unknown"

    assert code in _codes(_trial(None))
    assert code not in _codes(_trial(date(2026, 6, 9)))


def test_the_open_band_of_the_injury_is_a_notice() -> None:
    """From the 123rd day the clause is open: 12 May, not in April."""
    injury = WorkInjuryEvent(*_ALL_YEAR)
    may, april = (_run(injury, m, "metalmeccanico-confimi-pmi", "4") for m in (5, 4))

    assert "injury_top_up_open" in _codes(may)
    assert "injury_top_up_open" not in _codes(april)


@pytest.mark.parametrize(
    ("ratei", "indemnity"), [(None, "1556.41"), (Decimal(12), "1706.69")]
)
def test_the_stated_ratei_are_in_the_inail_base(
    ratei: Decimal | None, indemnity: str
) -> None:
    """1,656.98 / 173 x 40 / 6 = 63.85; with 12.00, or a twelfth, x 75% x 30."""
    injury = WorkInjuryEvent(*_ALL_YEAR, ratei)
    june = _run(injury, 6, "metalmeccanico-artigianato", "4")
    (decision,) = (d for d in june.decisions if d.capability == "workplace_injury")

    assert decision.inputs["indemnity"] == Decimal(indemnity)


def test_the_advance_is_of_the_days_the_treatment_lasts() -> None:
    """To 9 September: 2,021.61 / 168 x 39 / 6 x 75% x 9 = 527.97, nine days."""
    injury = WorkInjuryEvent(*_ALL_YEAR)
    result = _run(injury, 9, "logistica-trasporto-confetra-viaggiante", "C3")
    (advance,) = (i for i in result.pay_items if i.item_id.endswith("evt0_inail"))

    assert (advance.amount, advance.absence_days) == (Decimal("527.97"), 9)  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ("category", "saint", "asked"),
    [(None, "06-24", True), (_O, "06-24", False), (None, "06-10", False)],
    ids=["unknown", "operaio", "in-the-waiting-days"],
)
def test_the_category_is_asked_for_a_holiday_of_the_injury(
    category: WorkerCategory | None, saint: str, asked: bool
) -> None:
    """Injured on 8 June: the 10th is a waiting day, already paid in full."""
    injury = WorkInjuryEvent(date(2026, 6, 8), date(2026, 6, 30))
    result = _run(injury, 6, "aziende-termali-federterme", "4", category, None, saint)

    assert ("absence_holiday_category_unknown" in _codes(result)) is asked


def _leave(first: date, last: date, base: InpsSicknessBase) -> MaternityLeaveEvent:
    return MaternityLeaveEvent(first, last, maternity_base_pay=base)


def test_the_quotas_of_the_thirteenth_are_not_counted() -> None:
    """April: (2,000 + 166.67 + 10) / 30 x 80% x 30 = 1,741.33 of INPS.

    133.33 of them are of the 13th: 1,853.17 - 1,608.00 / 0.9051 = 76.57.
    """
    base = InpsSicknessBase(Decimal(2000), Decimal(120))
    leave = _leave(date(2026, 3, 1), date(2026, 7, 31), base)

    assert _top_up(_run(leave, 4, "tessile-smi", "3", _I)) == Decimal("76.57")


def test_only_the_normal_pay_of_the_stated_base_is_counted() -> None:
    """The base is 2,000 and 1,200 a year, the normal pay 1,916.84.

    1,946.84 - 1,916.84 x 80% / 0.9051 = 252.58.
    """
    base = InpsSicknessBase(Decimal(2000), Decimal(1200))
    leave = _leave(date(2026, 3, 1), date(2026, 7, 31), base)
    result = _run(leave, 4, "logistica-trasporto-confetra", "3", _I)

    assert _top_up(result) == Decimal("252.58")


def test_a_short_leave_may_be_the_later_part_of_another() -> None:
    """Turismo: five months of top-up, a leave of March alone."""
    base = InpsSicknessBase(Decimal(1400), Decimal(0))
    leave = _leave(date(2026, 3, 1), date(2026, 3, 31), base)
    result = _run(leave, 3, "turismo-federalberghi", "4", _I)

    assert _top_up(result) > 0
    assert "maternity_first_day_assumed" in _codes(result)


def test_the_category_is_asked_in_the_month_the_top_up_ends() -> None:
    """Multiservizi: four months from 16 October 2025 end on 15 February."""
    leave = MaternityLeaveEvent(date(2025, 10, 16), date(2026, 3, 16))
    february, march = (_run(leave, m, "multiservizi-anip", "4", None) for m in (2, 3))

    assert "maternity_category_unknown" in _codes(february)
    assert "maternity_category_unknown" not in _codes(march)
