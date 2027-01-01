"""The quotas of the 13th in the INPS maternity indemnity, left out of the top-up.

Tessile art. 95, nota a verbale n. 1: the top-up "non è comprensivo delle quote
afferenti la tredicesima mensilità e le retribuzioni differite ad essa
equiparate che sono invece a carico dell'INPS".  They stay with the worker and
the run of the 13th withholds them.  The month is worth 3,000 with one extra
month: 100 a day and 250 / 30 of rateo, of which INPS pays 80%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.base.rules import withheld_share
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.maternity.base.rules import ratei_share
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.rules import (
    InsuredPay,
    MonthPay,
    maternity_pay,
)
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.inputs import MaternityLeaveEvent
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_ONE = Decimal(1)
_BASE = InpsSicknessBase(Decimal(3000), Decimal(0), paid_days=26)


def _rules(**changes: object) -> MaternityRules:
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.maternity is not None
    data = {
        "integration_rate": _ONE,
        "integration_months": 5,
        "extra_months_withheld": True,
        "provenance": work.insured_absence.maternity.provenance,
    }
    return MaternityRules.model_validate(data | changes)


def _pay(month: int, last: int, withheld: Decimal, **changes: object) -> InsuredPay:
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        1,
        Decimal("0.1"),
    )
    return maternity_pay(
        date(2026, month, 1),
        date(2026, month, last),
        date(2026, 1, 16),
        pay,
        load_insured_absence_rates().maternity,
        _rules(**changes),
        withheld=withheld,
    )


def test_the_quota_stays_out_of_the_top_up() -> None:
    """April: 2,600 of INPS, 200 of them a thirteenth of it for the 13th.

    3,000 less 2,400 = 600; on the net, 3,000 - 2,400 / 0.9 = 333.33.
    """
    share = ratei_share(None, None, _ONE, None)
    april = _pay(4, 30, share)
    assert (april.indemnity, april.integration, april.insurer_ratei) == (
        Decimal("2600.00"),
        Decimal("600.00"),
        Decimal("200.00"),
    )
    assert _pay(4, 30, share, net_basis=True).integration == Decimal("333.33")
    whole = _pay(4, 30, Decimal(0))
    assert (whole.integration, whole.insurer_ratei) == (Decimal("400.00"), Decimal(0))


def test_only_the_days_with_a_top_up_are_withheld() -> None:
    """June: the five months end on the 15th, half of the 200; July: nothing."""
    share = ratei_share(None, None, _ONE, None)
    june = _pay(6, 30, share)
    assert (june.integration, june.insurer_ratei) == (Decimal("300.00"), Decimal(100))
    assert _pay(7, 31, share).insurer_ratei == 0


def test_the_days_of_the_second_period_are_withheld_too() -> None:
    """June: 15 days in full and 15 at 90%: 300 and (2,700 - 2,400) / 2 = 150."""
    share = ratei_share(None, None, _ONE, None)
    june = _pay(
        6,
        30,
        share,
        next_integration_rate=Decimal("0.9"),
        next_integration_months=1,
    )
    assert (june.integration, june.insurer_ratei) == (Decimal("450.00"), Decimal(200))


@pytest.mark.parametrize(
    ("base", "category", "extra", "rmgg", "share"),
    [
        (None, WorkerCategory.OPERAIO, "1", None, _ONE / 13),
        (None, None, "2", "100", Decimal(2) / 14),
        (_BASE, None, "1", None, _ONE / 13),
        (_BASE, WorkerCategory.OPERAIO, "1", "100", Decimal("0.1")),
        (_BASE, WorkerCategory.IMPIEGATO, "1", "100", Decimal(250) / 30 / 100),
        (_BASE, WorkerCategory.OPERAIO, "2", "80", Decimal("0.25")),
        (_BASE, WorkerCategory.OPERAIO, "1", "0", Decimal(0)),
        (
            InpsSicknessBase(Decimal(1200), Decimal(99), 10, Decimal(3000)),
            WorkerCategory.OPERAIO,
            "1",
            "100",
            Decimal("0.1"),
        ),
    ],
    ids=[
        "run",
        "no-base",
        "no-daily",
        "operaio",
        "impiegato",
        "two",
        "inps-direct",
        "hired-in-month",
    ],
)
def test_the_share_of_the_ratei(
    base: InpsSicknessBase | None,
    category: WorkerCategory | None,
    extra: str,
    rmgg: str | None,
    share: Decimal,
) -> None:
    """A twelfth of the month over 25 or 30 days, over the daily base."""
    daily = None if rmgg is None else Decimal(rmgg)
    assert ratei_share(base, category, Decimal(extra), daily) == pytest.approx(share)


def _share(rules: MaternityRules | None, payments: str | None) -> Decimal:
    series = None
    if payments is not None:
        period = ValidityPeriod(
            valid_from=date(2025, 1, 1), valid_until=None, value=Decimal(payments)
        )
        series = TimeSeries(periods=(period,))
    terms = cast(
        "InsuredTerms",
        SimpleNamespace(monthly_payments=series, category=WorkerCategory.OPERAIO),
    )
    event = cast(
        "MaternityLeaveEvent",
        SimpleNamespace(started_on=date(2026, 1, 16), maternity_base_pay=_BASE),
    )
    return withheld_share(rules, terms, event, Decimal(100))


def test_the_share_needs_the_clause_and_the_extra_months() -> None:
    """Zero without the clause, the rules, the payments or a 13th."""
    assert _share(_rules(), "13") == Decimal("0.1")
    assert _share(_rules(), "12") == 0
    assert _share(_rules(), "11") == 0
    assert _share(_rules(), None) == 0
    assert _share(None, "13") == 0
    assert _share(_rules(extra_months_withheld=False), "13") == 0


def test_a_part_of_the_extra_month_leaves_the_ratei_to_the_worker() -> None:
    """ANASTE art. 46 c. 23: 20% of the 13th, INPS paying the rest of it."""
    part = {"extra_months_withheld": False, "extra_month_share": Decimal("0.20")}

    assert _share(_rules(**part), "13") == Decimal("0.1")
    assert _share(_rules(**part), None) == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"normal_pay_indemnity": True},
        {
            "parental_sixth_month": True,
            "next_integration_rate": Decimal("0.5"),
            "next_integration_months": 1,
        },
    ],
    ids=["normal-pay", "parental"],
)
def test_the_ratei_are_kept_or_withheld(changes: dict[str, object]) -> None:
    """Not with the clause of the normal pay, nor with a parental month."""
    with pytest.raises(ValidationError, match="ratei withheld"):
        _rules(**changes)
    assert _rules(**(changes | {"extra_months_withheld": False}))
