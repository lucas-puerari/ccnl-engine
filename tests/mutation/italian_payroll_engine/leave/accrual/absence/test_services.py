"""The absences without pay of a month, less those the CCNL pays in part."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.agreement.validity.rules import (
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.accrual.absence.services import month_absences
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext


def _share(ccnl: CCNL, event: AbsenceEvent) -> Decimal:
    """Return the share of April 2026 ``event`` takes under ``ccnl``.

    April 2026 has 21 working days of a week of five.

    Returns:
        The share of the working days without pay.
    """
    request = PeriodCalculationRequest(
        PeriodId(2026, 4),
        date(2026, 4, 30),
        ccnl.meta.ccnl_id,
        ccnl.levels[0].code,
        EMPLOYER,
        events=(event,),
    )
    ctx = SimpleNamespace(
        request=request,
        repo=bundled_repository(),
        contract=SimpleNamespace(
            ccnl=ccnl,
            level=ccnl.levels[0],
            tctx=SimpleNamespace(competence=date(2026, 4, 1)),
        ),
    )
    return month_absences(cast("RunContext", ctx), frozenset()).share


@pytest.mark.parametrize(
    ("reason", "share"),
    [(None, Decimal(1) / 21), ("child_sickness", Decimal(0))],
    ids=["without-pay", "paid-in-part"],
)
def test_a_day_the_ccnl_pays_in_part_is_not_counted(
    reason: str | None, share: Decimal
) -> None:
    """One day of eight hours."""
    event = AbsenceEvent(date(2026, 4, 7), Decimal(8), reason=reason)
    assert _share(load_ccnl("metalmeccanico-confapi"), event) == share


def test_a_ccnl_without_work_rules_counts_every_reason() -> None:
    """Nothing says the reason is paid."""
    ccnl = load_ccnl("metalmeccanico-confapi").model_copy(update={"work_rules": None})
    event = AbsenceEvent(date(2026, 4, 7), Decimal(8), reason="child_sickness")
    assert _share(ccnl, event) == Decimal(1) / 21


def test_the_hours_of_a_day_are_those_of_the_first_of_the_month() -> None:
    """A divisor of 173 on 1 April and 156 from the 2nd: a day of 8 hours."""
    ccnl = load_ccnl("metalmeccanico-confapi")
    divisor = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2000, 1, 1),
                valid_until=date(2026, 4, 2),
                value=Decimal(173),
            ),
            ValidityPeriod(
                valid_from=date(2026, 4, 2), valid_until=None, value=Decimal(156)
            ),
        )
    )
    parameters = ccnl.parameters.model_copy(update={"hourly_divisor": divisor})
    changed = ccnl.model_copy(update={"parameters": parameters})
    event = AbsenceEvent(date(2026, 4, 7), Decimal(4))

    assert _share(changed, event) == Decimal("0.5") / 21
