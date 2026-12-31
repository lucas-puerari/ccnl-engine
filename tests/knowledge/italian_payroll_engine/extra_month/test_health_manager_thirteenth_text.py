"""Area Sanità Art. 67: thirteen instalments, with exit accrual by days."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"
_START = date(2026, 3, 1)


@pytest.mark.parametrize(
    ("agreement", "allowances"),
    [(_MEDICAL, ("728.15", "246.11")), (_HEALTH, ("124.19", "166.86"))],
    ids=[_MEDICAL, _HEALTH],
)
@pytest.mark.parametrize("unpaid", [False, True])
def test_exit_thirteenth_is_per_service_day(
    agreement: str, allowances: tuple[str, str], unpaid: bool
) -> None:
    """An exit on March 31 pays 31/365, or 30/365 with one unpaid day."""
    day = date(2026, 3, 2)
    events = (
        (
            AbsenceEvent(
                day,
                Decimal("7.6"),
                end_date=day,
                working_days=1,
                no_pay_due=True,
                suspends_accrual=True,
            ),
        )
        if unpaid
        else ()
    )
    result = commercio_run(
        *events,
        ccnl_id=agreement,
        level_code="DIRIGENTE",
        employment_period=EmploymentPeriod(
            _START, date(2026, 3, 31), ended_by=TerminationCause.RESIGNATION
        ),
        seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
    )
    (extra,) = (
        i.amount
        for i in result.pay_items
        if i.item_id == "extra_month_thirteenth_2026-03-regular"
    )
    assert extra == sum(
        (Decimal(amount) * (30 if unpaid else 31) / 365).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        for amount in ("3846.60", "38.47", *allowances)
    )
