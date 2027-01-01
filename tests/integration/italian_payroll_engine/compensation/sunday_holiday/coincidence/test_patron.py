"""Logistica Confetra art. 60 c. 2: the patron saint holiday on a Saturday."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req


def _sunday_holiday(patron: str | None) -> Decimal:
    request = _req(
        9,
        slug="logistica-trasporto-confetra",
        level="3",
        category=WorkerCategory.IMPIEGATO,
    )
    request = replace(
        request,
        employer=EmployerProfile(headcount=Headcount(50), patron_saint_day=patron),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    return sum(
        (i.amount for i in result.pay_items if "sunday_holiday" in i.item_id),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("patron", "paid"),
    [("09-19", True), ("09-18", False), (None, False)],
    ids=["saturday", "friday", "not-stated"],
)
def test_the_patron_on_a_saturday_is_paid_a_further_day(
    patron: str | None, *, paid: bool
) -> None:
    """19 September 2026 is a Saturday: 1/22 of the level 3 pay, 88.49."""
    assert _sunday_holiday(patron) == (Decimal("88.49") if paid else Decimal(0))
