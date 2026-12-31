"""A second period of the maternity top-up counted in months of the calendar.

Logistica art. 64 c. 1 b: "ed il 50% di essa per il 6° mese".  The sixth month
has the 28 to 31 days after the first five, not always 30.  The leave of the
examples starts on 1 February 2026: July is its sixth month.  The month is
worth 3,000 and INPS pays 80% of a daily base of 40, 32 a day.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.maternity.rules import top_up_of_category
from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    sixth_month_days,
)
from italian_payroll_engine.absence.insured.rules import MonthPay, maternity_pay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.parental.inputs import (
        ParentalLeaveEvent,
    )

_MONTHS = {"next_integration_rate": Decimal("0.5"), "next_integration_months": 1}
_DAYS = {"next_integration_rate": Decimal("0.5"), "next_integration_days": 30}


def _rules(**changes: object) -> MaternityRules:
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.maternity is not None
    data = {
        "integration_rate": Decimal(1),
        "integration_months": 5,
        "provenance": work.insured_absence.maternity.provenance,
    }
    return MaternityRules.model_validate(data | changes)


def _july(rules: MaternityRules) -> Decimal:
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal(0),
    )
    return maternity_pay(
        date(2026, 7, 1),
        date(2026, 7, 31),
        date(2026, 2, 1),
        pay,
        load_insured_absence_rates().maternity,
        rules,
        Decimal(40),
    ).integration


@pytest.mark.parametrize(
    ("ended", "changes", "last"),
    [
        (date(2026, 5, 31), _MONTHS, date(2026, 6, 30)),
        (date(2026, 6, 30), _MONTHS, date(2026, 7, 31)),
        (date(2026, 1, 31), _MONTHS, date(2026, 2, 28)),
        (date(2026, 1, 30), _MONTHS, date(2026, 2, 28)),
        (date(2026, 6, 14), _MONTHS, date(2026, 7, 14)),
        (date(2026, 6, 30), _DAYS, date(2026, 7, 30)),
        (date(2026, 6, 30), {}, date(2026, 6, 30)),
    ],
    ids=["30", "31", "28", "no-31st", "mid-month", "days", "none"],
)
def test_the_sixth_month_ends_with_the_calendar(
    ended: date, changes: dict[str, object], last: date
) -> None:
    """The days follow the month; a clause in days keeps its days."""
    assert _rules(**changes).next_integration_end(ended) == last


def test_the_31st_day_of_the_sixth_month_is_topped_up() -> None:
    """50% of 3,000 less 31 x 32 = 508; by 30 days, 508 x 30 / 31 = 491.61."""
    assert _july(_rules(**_MONTHS)) == Decimal("508.00")
    assert _july(_rules(**_DAYS)) == Decimal("491.61")
    assert _july(_rules()) == Decimal(0)


def test_a_parental_leave_has_the_whole_sixth_month() -> None:
    """The compulsory leave ends on 30 June: all of July, not 1 August."""
    event = cast(
        "ParentalLeaveEvent", SimpleNamespace(protection_ended_on=date(2026, 6, 30))
    )
    days = [date(2026, 6, 30) + timedelta(days=n) for n in range(40)]
    assert sixth_month_days(event, days, _rules(**_MONTHS)) == (days[1:32], False)
    assert sixth_month_days(event, days, _rules(**_DAYS)) == (days[1:31], False)
    assert sixth_month_days(event, days, _rules()) == ([], False)


@pytest.mark.parametrize(
    "changes",
    [
        {"next_integration_months": 1},
        {"next_integration_rate": Decimal("0.5")},
        _MONTHS | {"next_integration_days": 30},
        _MONTHS | {"next_integration_months": 0},
    ],
    ids=["no-rate", "no-length", "two-lengths", "no-month"],
)
def test_the_second_period_has_a_rate_and_one_length(
    changes: dict[str, object],
) -> None:
    """A rate alone, a length alone and two lengths are refused."""
    with pytest.raises(ValidationError):
        _rules(**changes)


def test_a_category_left_out_has_no_second_period() -> None:
    """The law alone: neither the first period nor the sixth month."""
    rules = _rules(
        **_MONTHS,
        integration_categories=(WorkerCategory.IMPIEGATO,),
        extra_months_withheld=True,
    )
    treatment = InsuredAbsenceRules(maternity=rules)
    law, _ = top_up_of_category(
        treatment, WorkerCategory.OPERAIO, date(2026, 2, 1), date(2026, 7, 1)
    )
    assert law is not None
    assert law.next_integration_months is None
    assert law.next_integration_rate is None
    assert not law.extra_months_withheld
    assert _july(law) == Decimal(0)
