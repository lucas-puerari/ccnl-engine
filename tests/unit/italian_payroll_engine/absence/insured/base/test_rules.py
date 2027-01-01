"""The base of a leave reads the monthly payments of the month before."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.base.rules import (
    LeaveBase,
    leave_base,
    payments_before,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import InpsSicknessBase
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms


def _terms(series: TimeSeries | None) -> InsuredTerms:
    return cast("InsuredTerms", SimpleNamespace(monthly_payments=series))


def test_the_payments_are_those_of_the_last_day_of_the_month_before() -> None:
    """A change on 28 February counts for a leave from 1 March, one after not."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1),
                valid_until=date(2026, 2, 28),
                value=Decimal(13),
            ),
            ValidityPeriod(
                valid_from=date(2026, 2, 28),
                valid_until=date(2026, 3, 1),
                value=Decimal(14),
            ),
            ValidityPeriod(
                valid_from=date(2026, 3, 1), valid_until=None, value=Decimal(15)
            ),
        )
    )

    assert payments_before(_terms(series), date(2026, 3, 1)) == Decimal(14)
    assert payments_before(_terms(series), date(2026, 3, 31)) == Decimal(14)


def test_without_payments_before_the_series_none_is_known() -> None:
    """No series, or a leave before it starts, has no payments."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 3, 1), valid_until=None, value=Decimal(13)
            ),
        )
    )

    assert payments_before(_terms(None), date(2026, 3, 1)) is None
    assert payments_before(_terms(series), date(2026, 3, 1)) is None


def _base(
    category: WorkerCategory | None,
    *,
    inps_direct: bool,
    capability: str = "maternity_leave",
    field: str = "MaternityLeaveEvent.maternity_base_pay",
) -> LeaveBase:
    """Exercise the daily-base selection without the posting pipeline.

    Returns:
        The base and issues for a leave without a stated base.
    """
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(14)
            ),
        )
    )
    terms = SimpleNamespace(
        monthly_payments=series, category=category, inps_direct=inps_direct
    )
    return leave_base(
        None,
        cast("InsuredTerms", terms),
        date(2026, 3, 1),
        capability=capability,
        field=field,
        code="maternity_base_unknown",
    )


def test_a_leave_inps_pays_directly_has_a_base_of_zero() -> None:
    """Zero, not unknown: the run posts no indemnity and asks for nothing."""
    assert _base(WorkerCategory.IMPIEGATO, inps_direct=True) == LeaveBase(Decimal(0))


def test_stated_prior_pay_gives_the_daily_base_without_issues() -> None:
    """Art. 23: a clerk takes a thirtieth of the prior wage plus its 13th rateo."""
    ctx = event_context(_req(3, category=WorkerCategory.IMPIEGATO))
    base = leave_base(
        InpsSicknessBase(Decimal(2400), Decimal(0)),
        present(ctx.insured),
        date(2026, 3, 2),
        capability="maternity_leave",
        field="MaternityLeaveEvent.maternity_base_pay",
        code="maternity_base_unknown",
    )
    assert base == LeaveBase((Decimal(2400) + Decimal(200)) / 30)


def test_a_base_the_leave_does_not_state_names_its_field() -> None:
    """An impiegata: the issue names the field of the event, not its class."""
    base = _base(WorkerCategory.IMPIEGATO, inps_direct=False)

    assert base.rmgg is None
    (issue,) = base.issues
    assert issue.status is CalculationStatus.PROVISIONAL
    assert (issue.fact, issue.capability, issue.blocks) == (
        "maternity_base_pay",
        "maternity_leave",
        True,
    )


@pytest.mark.parametrize(
    ("capability", "field"),
    [
        ("maternity_leave", "MaternityLeaveEvent.maternity_base_pay"),
        ("paternity_leave", "PaternityLeaveEvent.paternity_base_pay"),
        ("parental_leave", "ParentalLeaveEvent.parental_base_pay"),
        ("parental_leave", "HourlyParentalLeaveEvent.parental_base_pay"),
        ("gender_violence_leave", "GenderViolenceLeaveEvent.violence_base_pay"),
    ],
)
def test_a_base_the_engine_cannot_compute_explains_the_fallback(
    capability: str, field: str
) -> None:
    """Unknown category: the run uses its own pay without adding a blocker."""
    base = _base(None, inps_direct=False, capability=capability, field=field)
    assert base.rmgg is None
    (notice,) = base.issues
    assert notice.code == f"{capability}_run_pay_fallback"
    assert field in notice.message
    assert notice.status is CalculationStatus.FINAL
    assert notice.capability == capability
    assert notice.blocks is False
