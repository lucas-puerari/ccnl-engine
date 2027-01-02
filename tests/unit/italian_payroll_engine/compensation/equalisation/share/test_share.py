"""The share of the reference year an elemento perequativo pays, by hand."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.share.rules import served
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts

_ELEMENT = load_ccnl("metalmeccanica-cooperative").parameters.equalisation_elements[0]
_OLD = date(2020, 1, 1)


def _share(
    hired: date | None,
    ended: date | None = None,
    *,
    paid: tuple[int, int] = (2026, 6),
    absent: int | None = None,
    lost: int | None = None,
    **changes: Any,  # noqa: ANN401
) -> Decimal:
    """Return the share of an element paid in the month ``paid``.

    Returns:
        What :func:`served` gives with ``changes`` to the element: by default
        in service on 1 January, over the year before, by months of 16 days.
    """
    fields = {
        "in_service_month_before": False,
        "in_service_payment_month": False,
        "reference_year_before": True,
        "worked_days": False,
        "month_min_days": 16,
    }
    cause = None if ended is None else TerminationCause.RESIGNATION
    request = SimpleNamespace(
        employment_period=None
        if hired is None
        else EmploymentPeriod(hired, ended, cause),
        period_id=SimpleNamespace(year=paid[0], month=paid[1]),
        prior_year=PriorYearTaxFacts(
            unpaid_absence_days=absent, unprotected_absence_months=lost
        ),
    )
    element = _ELEMENT.model_copy(update={**fields, **changes})
    return served(element, cast("Any", request))


@pytest.mark.parametrize(
    ("hired", "ended", "months"),
    [
        (None, None, 0),
        (_OLD, None, 12),
        (date(2025, 1, 1), None, 12),
        (date(2025, 3, 10), None, 10),
        (date(2025, 12, 16), None, 1),
        (date(2025, 12, 17), None, 0),
        (date(2026, 1, 1), None, 0),
        (_OLD, date(2025, 12, 31), 0),
        (_OLD, date(2026, 1, 1), 12),
        (_OLD, date(2026, 6, 20), 12),
    ],
)
def test_the_months_of_the_year_before(
    hired: date | None, ended: date | None, months: int
) -> None:
    """A month counts from 16 days; out before 1 January nothing is owed."""
    assert _share(hired, ended) == Decimal(months) / 12


@pytest.mark.parametrize(
    ("hired", "lost", "only", "months"),
    [
        (_OLD, 3, True, 9),
        (_OLD, 3, False, 12),
        (_OLD, None, True, 12),
        (_OLD, 0, True, 12),
        (date(2025, 11, 1), 2, True, 0),
        (date(2025, 11, 1), 3, True, 0),
    ],
)
def test_the_months_of_an_unprotected_absence_are_not_served(
    hired: date, lost: int | None, only: bool, months: int
) -> None:
    """Only where the clause says so, and never below none."""
    found = _share(hired, lost=lost, protected_months_only=only)
    assert found == Decimal(months) / 12


def test_the_days_that_make_a_month_are_those_of_the_element() -> None:
    """Hired on the 17th, December has 15 days."""
    assert _share(date(2025, 12, 17), month_min_days=15) == Decimal(1) / 12


@pytest.mark.parametrize(
    ("hired", "ended", "months"),
    [
        (_OLD, None, 12),
        (date(2026, 1, 1), None, 12),
        (date(2026, 1, 2), None, 0),
        (_OLD, date(2026, 6, 20), 6),
        (_OLD, date(2026, 6, 10), 5),
    ],
)
def test_the_months_of_the_year_of_payment(
    hired: date, ended: date | None, months: int
) -> None:
    """In service on 1 January, up to the end of the employment."""
    assert _share(hired, ended, reference_year_before=False) == Decimal(months) / 12


@pytest.mark.parametrize(
    ("hired", "year", "absent", "days", "of"),
    [
        (_OLD, 2026, None, 365, 365),
        (_OLD, 2026, 65, 300, 365),
        (date(2025, 12, 1), 2026, 40, 0, 365),
        (date(2025, 12, 31), 2026, None, 1, 365),
        (date(2024, 7, 1), 2025, None, 184, 366),
        (date(2024, 7, 1), 2025, 4, 180, 366),
    ],
)
def test_the_days_worked_over_those_of_the_year(
    hired: date, year: int, absent: int | None, days: int, of: int
) -> None:
    """Turismo art. 13 c. 5: the days of employment less the unpaid ones."""
    share = _share(hired, paid=(year, 10), absent=absent, worked_days=True)

    assert share == Decimal(days) / Decimal(of)


@pytest.mark.parametrize(
    ("month", "hired", "ended", "months"),
    [
        (6, date(2026, 6, 30), None, 6),
        (6, date(2026, 7, 1), None, 0),
        (6, _OLD, date(2026, 6, 1), 5),
        (6, _OLD, date(2026, 5, 31), 0),
        (11, date(2026, 11, 30), None, 1),
        (11, date(2026, 12, 1), None, 0),
        (12, date(2026, 12, 10), None, 1),
        (12, _OLD, None, 12),
    ],
)
def test_in_service_in_the_month_of_payment(
    month: int, hired: date, ended: date | None, months: int
) -> None:
    """One day of that month is enough, its first or its last."""
    share = _share(
        hired,
        ended,
        paid=(2026, month),
        in_service_payment_month=True,
        reference_year_before=False,
    )

    assert share == Decimal(months) / 12


@pytest.mark.parametrize(
    ("month", "hired", "ended", "months"),
    [
        (10, date(2026, 3, 1), None, 10),
        (10, date(2026, 3, 2), None, 0),
        (10, _OLD, date(2026, 9, 1), 8),
        (10, _OLD, date(2026, 8, 31), 0),
        (8, date(2026, 1, 1), None, 12),
        (8, date(2026, 1, 2), None, 0),
        (12, date(2026, 5, 1), None, 8),
        (12, date(2026, 5, 2), None, 0),
    ],
)
def test_in_service_in_the_month_before_with_six_months(
    month: int, hired: date, ended: date | None, months: int
) -> None:
    """Paid in October: in service on 1 September, hired by 1 March."""
    share = _share(
        hired,
        ended,
        paid=(2026, month),
        in_service_month_before=True,
        reference_year_before=False,
    )

    assert share == Decimal(months) / 12


@pytest.mark.parametrize(
    ("month", "hired", "months"),
    [
        (7, date(2025, 12, 1), 1),
        (7, date(2025, 12, 2), 0),
        (1, date(2025, 6, 1), 7),
        (1, date(2025, 6, 2), 0),
        (2, date(2025, 7, 1), 6),
        (2, date(2025, 7, 2), 0),
    ],
)
def test_the_six_months_may_start_in_the_year_before(
    month: int, hired: date, months: int
) -> None:
    """Paid in July: June is the month before, hired by 1 December."""
    share = _share(hired, paid=(2026, month), in_service_month_before=True)

    assert share == Decimal(months) / 12
