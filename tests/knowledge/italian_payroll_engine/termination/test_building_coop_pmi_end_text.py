"""Building cooperatives and PMI: transfers, calls, notice, probation, TFR, fines.

Cooperatives: text of 24 May 2004 (CNEL 657) and accord of 3 March 2022 (PDF pages);
PMI: text of 15 April 2025 (PDF pages).  Level 5 of the impiegati in 2026: 1,735.66 +
525.21 + 10.33 = 2,271.20 and 1,631.98 + 524.31 + 10.33 = 2,166.62.

- Arts. 91-92 and 56-57 (pp. 90-91): 15% of the expenses; half a month or a month of
  the pay without the EDR, and five days for each member of the family;
- Arts. 90 and 54 (p. 90): two hours by day and three at night for a sudden call;
- 2022 pp. 18-19: 7 or 10 working days; levels 4 and 5 one month and a half; Arts. 32
  and 71 (pp. 66, 99): a week or 10 calendar days;
- 2022 p. 16 and Art. 43 (p. 84): a dismissal in the probation is paid to the half or
  the end of the month;
- Arts. 36, 33 and 72 (pp. 67, 100): the closed lists of the TFR;
- Arts. 27 and 92 (p. 151): 150 hours of study; 2008 p. 42 and Art. 100 (p. 177):
  three hours of fine; Arts. 74 and 75 (p. 102): the dues.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    CallBackEvent,
    DisciplinaryFineEvent,
    HardshipWorkEvent,
    OvertimeEvent,
    StudyPermitEvent,
    StudyPermitKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
    tfr_quota,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)

_CO, _PM = "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
_CLERK, _OPERAIO = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
_FIFTH = " 5 impiegato"
_DAY = date(2026, 3, 10)
_DISMISSAL, _RESIGNATION = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


def _added(worker: str, event: WorkEvent, hours: int | None = None) -> Decimal:
    plain = building_payslip(worker, hours=hours)
    paid = building_payslip(worker, hours=hours, events=(event,))
    return paid.period_gross - plain.period_gross


@pytest.mark.parametrize("ccnl", [_CO, _PM], ids=["coop", "pmi"])
@pytest.mark.parametrize(
    ("overnight", "refunded", "expenses", "amount"),
    [(True, "both", 120, "18.00"), (False, "one", 30, "4.50")],
    ids=["night", "day"],
)
def test_a_trasferta_of_an_impiegato(
    ccnl: str,
    overnight: bool,
    refunded: Literal["one", "both"],
    expenses: int,
    amount: str,
) -> None:
    """15% of 120.00 of board and lodging, of 30.00 of board."""
    trip = TravelAllowanceEvent(
        _DAY,
        1,
        outside_municipality=True,
        meals_lodging=refunded,
        overnight=overnight,
        documented_expenses=Decimal(expenses),
        hours_away=Decimal(10),
    )
    assert _added(ccnl + _FIFTH, trip) == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl", "family", "amount"),
    [
        # 2,260.87 / 2; 2,260.87 + 3 x 40 x 2,260.87 / 173
        (_CO, 0, "1130.44"),
        (_CO, 3, "3829.10"),
        # 2,156.29 / 2; 2,156.29 + 3 x 40 x 2,156.29 / 173
        (_PM, 0, "1078.15"),
        (_PM, 3, "3651.98"),
    ],
    ids=["coop_alone", "coop_family", "pmi_alone", "pmi_family"],
)
def test_the_transfer_of_an_impiegato(ccnl: str, family: int, amount: str) -> None:
    """The half or the whole month, and five days for each who moves along."""
    moved = TravelAllowanceEvent(
        _DAY,
        1,
        outside_municipality=True,
        meals_lodging="none",
        relocation=True,
        dependants=min(family, 1),
        dependent_children=max(family - 1, 0),
    )
    assert abs(_added(ccnl + _FIFTH, moved) - Decimal(amount)) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("ccnl", "at_night", "pay"),
    [
        (_CO, False, "26.14"),
        (_CO, True, "39.21"),
        (_PM, False, "24.93"),
        (_PM, True, "37.39"),
    ],
    ids=["coop_day", "coop_night", "pmi_day", "pmi_night"],
)
def test_a_sudden_call(ccnl: str, at_night: bool, pay: str) -> None:
    """Two or three hours of 2,260.87 or 2,156.29 over 173."""
    call = CallBackEvent(_DAY, at_night=at_night)
    assert _added(ccnl + _FIFTH, call) == Decimal(pay)


@pytest.mark.parametrize(
    ("ccnl", "level", "category", "hired", "notice"),
    [
        # 1,975.18 x 7 / 22 and 10 / 22: the working days of June 2026
        (_CO, "3", _OPERAIO, date(2025, 5, 1), "628.47"),
        (_CO, "3", _OPERAIO, date(2022, 1, 1), "897.81"),
        # 1,944.71 x 7 / 30 and 10 / 30
        (_PM, "3", _OPERAIO, date(2025, 5, 1), "453.77"),
        (_PM, "3", _OPERAIO, date(2022, 1, 1), "648.24"),
        # (2,271.20 + 2 x 10.46) x 14 / 12 x (1.5 + 5 / 30)
        (_CO, "5", _CLERK, date(2022, 1, 1), "4456.90"),
        # (2,166.62 + 2 x 10.46) x 14 / 12 x (1.5 + 5 / 30)
        (_PM, "5", _CLERK, date(2022, 1, 1), "4253.55"),
    ],
    ids=[
        "coop_operaio",
        "coop_operaio_10",
        "pmi_operaio",
        "pmi_operaio_10",
        "coop_impiegato",
        "pmi_impiegato",
    ],
)
def test_the_notice(
    ccnl: str,
    level: str,
    category: WorkerCategory,
    hired: date,
    notice: str,
) -> None:
    """An act of 10 June: that of the impiegati runs from the 15th."""
    result = terminate(Leaver(ccnl, level, hired, category), date(2026, 6, 10))
    assert decision(result, "notice_indemnity_due").amount == Decimal(notice)


@pytest.mark.parametrize(
    ("ccnl", "level", "terms"),
    [
        (_CO, "8", [(1, 0), (2, 0), (3, 0)]),
        (_CO, "6", [(1, 0), (2, 0), (3, 0)]),
        (_CO, "5", [(1, 0), (1, 0), (2, 0)]),
        (_CO, "4", [(1, 0), (1, 0), (2, 0)]),
        (_CO, "3", [(0, 15), (1, 0), (1, 0)]),
        (_PM, "7", [(1, 0), (1, 15), (2, 0)]),
        (_PM, "4", [(0, 22), (1, 0), (1, 15)]),
        (_PM, "3", [(0, 15), (0, 22), (1, 0)]),
    ],
)
def test_the_notice_of_an_impiegato_who_leaves(
    ccnl: str, level: str, terms: list[tuple[int, int]]
) -> None:
    """Up to five years, to ten, above: own terms (2022 p. 19) or the half (p. 100)."""
    read = [length(ccnl, level, m, _CLERK, _RESIGNATION) for m in (36, 90, 150)]
    assert read == terms


@pytest.mark.parametrize(("ccnl", "level"), [(_CO, "5"), (_CO, "7"), (_PM, "5")])
def test_an_operaio_of_a_high_level_has_the_days(ccnl: str, level: str) -> None:
    """Arts. 32: every operaio, those "di 5° livello e superiori" too."""
    assert length(ccnl, level, 36, _OPERAIO, _RESIGNATION) == (0, 7)
    assert length(ccnl, level, 48, _OPERAIO, _RESIGNATION) == (0, 10)


def test_the_fourth_level_of_the_cooperatives_has_the_notice_of_the_fifth() -> None:
    """2022 p. 19: "gli impiegati di quarto livello", a month and a half.

    (1,553.74 + 521.70 + 10.33 + 2 x 9.62) x 14 / 12 x (1.5 + 5 / 30).
    """
    worker = Leaver(_CO, "4", date(2022, 1, 1), _CLERK)
    result = terminate(worker, date(2026, 6, 10))
    assert decision(result, "notice_indemnity_due").amount == Decimal("4093.08")


def _month(result: PeriodResult) -> Decimal:
    kept = ("base_salary", "allowance_CONTINGENZA", "allowance_EDR")
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith(kept)), Decimal(0)
    )


@pytest.mark.parametrize(
    ("ccnl", "cause", "day", "pay"),
    [
        # 88 hours to the 15th, the month, 64 hours to the 10th, over 173
        (_CO, _DISMISSAL, 10, "1155.29"),
        (_CO, _DISMISSAL, 20, "2271.20"),
        (_CO, _RESIGNATION, 10, "840.21"),
        (_PM, _DISMISSAL, 10, "1102.09"),
        (_PM, _DISMISSAL, 20, "2166.62"),
        (_PM, _RESIGNATION, 10, "801.52"),
    ],
)
def test_the_end_in_the_probation(
    ccnl: str, cause: TerminationCause, day: int, pay: str
) -> None:
    """A dismissal is paid to the half or to the end of June."""
    worker = Leaver(ccnl, "5", date(2026, 4, 1), _CLERK)
    result = terminate(
        worker, date(2026, 6, day), cause, probation_until=date(2026, 8, 31)
    )
    assert abs(_month(result) - Decimal(pay)) <= Decimal("0.02")


@pytest.mark.parametrize("ccnl", [_CO, _PM], ids=["coop", "pmi"])
@pytest.mark.parametrize(
    ("event", "enters"),
    [
        (OvertimeEvent(event_date=_DAY, hours=Decimal(10)), False),
        (HardshipWorkEvent(_DAY, Decimal(8), ("scavo_cimiteri",)), False),
        (HardshipWorkEvent(_DAY, Decimal(8), ("cassoni_fino_10",)), True),
    ],
    ids=["overtime", "group_a", "group_c"],
)
def test_the_tfr_of_the_closed_list(ccnl: str, event: WorkEvent, enters: bool) -> None:
    """What is out moves the quota by the 0.50% of the INPS base alone."""
    worker = f"{ccnl} 3 operaio"
    plain = building_payslip(worker, hours=173, province="IT-RM")
    paid = building_payslip(worker, hours=173, province="IT-RM", events=(event,))
    gained = paid.period_gross - plain.period_gross
    share = gained / Decimal("13.5") if enters else Decimal(0)
    moved = tfr_quota(paid) - tfr_quota(plain)
    assert abs(moved - share + gained * Decimal("0.005")) <= Decimal("0.02")


@pytest.mark.parametrize("ccnl", [_CO, _PM], ids=["coop", "pmi"])
def test_the_hours_of_study_are_150(ccnl: str) -> None:
    """The hour that makes 150 keeps the pay; one more is refused."""
    kind = StudyPermitKind.RIGHT_TO_STUDY
    whole = StudyPermitEvent(_DAY, kind, Decimal(8), Decimal(142))
    assert _added(ccnl + _FIFTH, whole) == 0
    beyond = StudyPermitEvent(_DAY, kind, Decimal(1), Decimal(150))
    with pytest.raises(InvalidInputError):
        building_payslip(ccnl + _FIFTH, events=(beyond,))


@pytest.mark.parametrize(
    ("worker", "hours", "absence", "withheld"),
    [
        (f"{_CO} 3 operaio", 173, False, "34.07"),
        (_CO + _FIFTH, None, False, "39.21"),
        (f"{_PM} 3 operaio", 173, False, "33.54"),
        (f"{_PM} 3 operaio", 173, True, "33.54"),
        (_PM + _FIFTH, None, False, "37.39"),
    ],
    ids=[
        "coop_operaio",
        "coop_impiegato",
        "pmi_operaio",
        "pmi_absent",
        "pmi_impiegato",
    ],
)
def test_the_most_of_a_fine(
    worker: str, hours: int | None, absence: bool, withheld: str
) -> None:
    """Fifty euro are cut to three hours, off the net alone."""
    fine = DisciplinaryFineEvent(_DAY, Decimal(50), unjustified_absence=absence)
    plain = building_payslip(worker, hours=hours)
    fined = building_payslip(worker, hours=hours, events=(fine,))
    assert fined.period_gross == plain.period_gross
    assert amounts(fined, "disciplinary_fine") == [Decimal(withheld)]


@pytest.mark.parametrize("ccnl", [_CO, _PM], ids=["coop", "pmi"])
def test_the_dues_of_a_delegation(ccnl: str) -> None:
    """20.00 a month signed by the worker come off the net alone."""
    plain = building_payslip(ccnl + _FIFTH)
    delegated = building_payslip(ccnl + _FIFTH, dues="20.00")
    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - Decimal("20.00")
