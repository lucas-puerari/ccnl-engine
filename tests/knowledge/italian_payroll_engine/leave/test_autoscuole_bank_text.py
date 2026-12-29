"""Autoscuole: the overtime bank of art. 16, by hand.

Signed CCNL of 28 February 2023 (p. 19): c. 14, "Le ore non godute come permessi
compensativi dovranno essere retribuite alla fine di ogni anno"; c. 15, the
premiums "verranno comunque pagate con la retribuzione del mese di effettuazione".
The permits of the abolished holidays are paid "entro il mese di gennaio
successivo" (art. 12 c. 3, p. 16).

Level 4 over 170 (art. 13 c. 3).  June 2026: 1509.81 / 170 = 8.881235; two hours
at 15% are 2.66 of premium.  From November 1649.81 / 170 = 9.704765: two hours
left are 19.41 in December 2026 (17.76 at the pay before the renewal), three
hours 29.11.  Overtime is out of the TFR base, and so are its banked hours.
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
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    LeaveBucket,
    LeaveTakenEvent,
    OvertimeEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 2)
_BANK = LeaveBucket.BANCA_ORE
_TWO_LEFT = LeaveBalance(_BANK, 2026, Decimal(24), Decimal(0))
_PERMITS = LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal(12), Decimal(0))


def _run(
    month: int,
    *events: WorkEvent,
    opening: PeriodState | None = None,
    ended: date | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, ended),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),
            opening_state=opening or fresh_tax_year(2026),
        )
    )


def _state(*balances: LeaveBalance) -> PeriodState:
    return fresh_tax_year(2026, leave_balances=balances)


def _paid(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.removeprefix("leave_").rsplit("_2026", 1)[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


def _tfr(result: PeriodResult) -> object:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


def _banked(result: PeriodResult, year: int = 2026) -> LeaveBalance:
    (found,) = (
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is _BANK and b.year == year
    )
    return found


@pytest.mark.census("autoscuole-unasca")
def test_the_hours_left_are_paid_in_december() -> None:
    """2.66 in June, nothing in November, 19.41 in December, out of the TFR."""
    june = _run(6, OvertimeEvent(date(2026, 6, 10), Decimal(2), banked=True))
    (premium,) = (i for i in june.pay_items if "evt0" in i.item_id)
    assert premium.amount == Decimal("2.66")
    assert _banked(june).residual == Decimal(2)
    assert _paid(june) == {}

    assert _paid(_run(11, opening=_state(_TWO_LEFT))) == {}
    december = _run(12, opening=_state(_TWO_LEFT))
    assert _paid(december) == {"banca_ore": Decimal("19.41")}
    assert _banked(december).settled
    assert "banked_overtime_paid_late" not in {i.code for i in december.issues}
    assert _tfr(december) == _tfr(_run(12))


def test_the_permits_of_the_abolished_holidays_stay_in_january() -> None:
    """One hour of 2025 is paid in January, 8.88; the bank of the year is not."""
    left = _run(1, opening=_state(_PERMITS, _TWO_LEFT))
    assert _paid(left) == {"ex_festivita": Decimal("8.88")}


@pytest.mark.census("autoscuole-unasca")
def test_the_hours_of_an_earlier_year_are_paid_by_the_first_run() -> None:
    """Two hours of 2025 no December run paid: 17.76 in the first run given them."""
    left = LeaveBalance(_BANK, 2025, Decimal(24), Decimal(0))
    february = _run(2, opening=_state(left, _TWO_LEFT))
    assert _paid(february) == {"banca_ore": Decimal("17.76")}
    assert (_banked(february, 2025).settled, _banked(february).settled) == (True, False)
    assert "banked_overtime_paid_late" in {i.code for i in february.issues}


def test_the_next_run_refuses_the_hours_of_december() -> None:
    """The refusal says to calculate December again."""
    late = OvertimeEvent(date(2025, 12, 30), Decimal(1), banked=True)
    with pytest.raises(InvalidInputError, match="run of its month again"):
        _run(1, late)


@pytest.mark.census("autoscuole-unasca")
def test_the_hours_banked_in_december() -> None:
    """Two hours left and one banked on 30 December: three hours, 29.11."""
    late = OvertimeEvent(date(2026, 12, 30), Decimal(1), banked=True)
    december = _run(12, late, opening=_state(_TWO_LEFT))
    assert _paid(december) == {"banca_ore": Decimal("29.11")}


@pytest.mark.census("autoscuole-unasca")
def test_the_hours_rested_are_not_paid() -> None:
    """Two hours banked, one rested in December: one hour, 9.70."""
    rest = LeaveTakenEvent(date(2026, 12, 9), _BANK, Decimal(1))
    december = _run(12, rest, opening=_state(_TWO_LEFT))
    assert _paid(december) == {"banca_ore": Decimal("9.70")}


@pytest.mark.census("autoscuole-unasca")
def test_the_end_of_the_employment_pays_the_bank() -> None:
    """An end on 30 June pays the two hours, 17.76."""
    june = _run(6, opening=_state(_TWO_LEFT), ended=date(2026, 6, 30))
    assert _paid(june)["banca_ore"] == Decimal("17.76")
