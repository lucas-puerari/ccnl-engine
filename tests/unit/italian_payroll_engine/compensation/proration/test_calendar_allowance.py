"""Keep allowance service days separate from ordinary month quotas."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.validators import (
    allowance_payment_notices,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.proration.results import RunProration
from italian_payroll_engine.compensation.proration.rules import MonthProration


def test_calendar_allowance_keeps_day_31_and_other_items_do_not() -> None:
    """For a March 22 hire, 10/30 of RPD versus 9/30 of generic pay."""
    school = load_ccnl("istruzione-ricerca-aran")
    allowance = next(
        a
        for a in school.level_by_code("DOCENTE_SECONDARIA").fixed_allowances
        if a.code == "RPD_0"
    )
    ordinary = allowance.model_copy(update={"calendar_thirtieths": False})
    chain = MonthlyPayChain(
        Decimal(1500), Decimal(0), ((allowance, Decimal(205)), (ordinary, Decimal(120)))
    )
    for last, rpd in ((30, "61.50"), (31, "68.33")):
        span = date(2026, 3, 22), date(2026, 3, last)
        actual = RunProration(
            span, MonthProration.of(DailyDivisorMethod.BY_30, span)
        ).apply(chain)
        assert actual.base == Decimal(450)
        assert tuple(amount for _, amount in actual.allowances) == (
            Decimal(rpd),
            Decimal(36),
        )


@pytest.mark.parametrize("source", [False, True])
def test_notice_requires_a_paid_allowance_and_the_matching_role(
    *, source: bool
) -> None:
    """The reading never blocks or appears for an unrelated role or zero pay."""
    school = load_ccnl("istruzione-ricerca-aran")
    item = next(
        a
        for a in school.level_by_code("DOCENTE_SECONDARIA").fixed_allowances
        if a.code == "RPD_0"
    )
    allowance = item if source else item.model_copy(update={"provenance": None})
    paid = MonthlyPayChain(Decimal(0), Decimal(0), ((allowance, Decimal(1)),))
    assert allowance_payment_notices(paid, None) == ()
    assert (
        allowance_payment_notices(
            paid, frozenset({"school_annual_or_june_appointment"})
        )
        == ()
    )
    short = frozenset({"school_short_appointment"})
    assert allowance_payment_notices(paid.scaled(Decimal(0)), short) == ()
    (notice,) = allowance_payment_notices(paid, short)
    assert notice.blocks is False
    assert notice.code == "allowance_payment_reading"
    assert notice.capability == "fixed_allowance"
    assert (notice.source is not None) is source
    assert (
        notice.message == allowance.payment_notices_by_role["school_short_appointment"]
    )
