"""Autoscuole UNASCA: the unpaid leaves out of the seniority.

CCNL of 28 February 2023: the leave after the comporto (art. 23 A c. 9, p. 23),
"non è computabile ad alcun effetto contrattuale nell'anzianità di servizio";
the rehabilitation from drugs (art. 23 E, pp. 25-27), "senza decorrenza di
anzianità"; from alcohol (art. 23 F, pp. 27-28), "per alcun istituto".

June 2026, level 4: the 22 working days take off the whole 1,509.81, and the
month accrues no ferie and no permits.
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
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 2)
_REASONS = ("leave_after_comporto", "drug_rehabilitation", "alcohol_rehabilitation")


def _run(
    reason: str, last: int = 30, days: int = 22, suspends: bool | None = None
) -> PeriodResult:
    leave = AbsenceEvent(
        date(2026, 6, 1),
        Decimal("7.8") * days,
        end_date=date(2026, 6, last),
        working_days=days,
        suspends_accrual=suspends,
        no_pay_due=True,
        reason=reason,
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 30),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                full_time_week_days=5,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=(leave,)),
        )
    )


def _accrued(result: PeriodResult) -> Decimal:
    balances = result.closing_state.accrual.leave.balances
    return sum((b.accrued_twelfths for b in balances), Decimal(0))


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize("reason", _REASONS, ids=_REASONS)
def test_a_leave_out_of_the_seniority(reason: str) -> None:
    """No pay and no accrual, without the caller saying it suspends."""
    result = _run(reason)
    (item,) = (i for i in result.pay_items if i.kind == "absence_deduction")
    assert item.amount == Decimal("1509.81")
    assert _accrued(result) == Decimal(0)
    assert _accrued(_run("other", suspends=False)) > Decimal(0)
    assert not [i for i in result.issues if i.fact == "suspends_accrual"]
    with pytest.raises(InvalidInputError, match=reason):
        _run(reason, suspends=False)


@pytest.mark.census("autoscuole-unasca")
def test_the_tfr_goes_on_past_the_leave() -> None:
    """Art. 23 A c. 11 (p. 23): out of the seniority, "salvo" the notice and the TFR.

    The TFR of the month is 1509.81 / 13.5 = 111.84; during the leave before
    it, nothing.
    """

    def tfr(result: PeriodResult) -> Decimal:
        return sum(
            (i.amount for i in result.pay_items if i.kind == "tfr_accrual_item"),
            Decimal(0),
        )

    suspended = _run("suspension_after_leave")
    assert tfr(suspended) == Decimal("111.84")
    assert _accrued(suspended) == Decimal(0)
    assert tfr(_run("leave_after_comporto")) == Decimal(0)


@pytest.mark.census("autoscuole-unasca")
def test_the_end_of_the_leave_asks_for_the_seniority() -> None:
    """A leave to 12 June is noticed; one to the end of the month may go on."""

    def notices(last: int, days: int) -> list[bool]:
        issues = _run("alcohol_rehabilitation", last, days).issues
        return [i.blocks for i in issues if i.code == "leave_in_seniority"]

    assert notices(12, 10) == [False]
    assert notices(30, 22) == []
