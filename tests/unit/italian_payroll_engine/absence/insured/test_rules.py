"""The maternity daily base of art. 23 D.Lgs. 151/2001."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.rules import MonthPay, maternity_daily_base
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.term.rules import DailyQuota


def test_cash_supplements_outside_tfr_are_a_share_of_the_absence_base() -> None:
    """Only deductible cash outside TFR counts (e.g. the EDR in Termali)."""
    value = Decimal(10)
    series = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=date(2026, 1, 1), valid_until=None, value=value),
        )
    )
    allowance = Allowance(
        code="edr", description="EDR", monthly=series, tfr_relevant=False
    )
    in_tfr = allowance.model_copy(update={"code": "cash", "tfr_relevant": True})
    outside_quota = allowance.model_copy(
        update={"code": "outside_quota", "absence_relevant": False}
    )
    board = allowance.model_copy(update={"code": "board", "in_kind": True})
    pay = MonthPay(
        MonthlyPayChain(
            Decimal(1880),
            Decimal(100),
            tuple((a, value) for a in (allowance, in_tfr, outside_quota, board)),
        ),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        1,
        Decimal(0),
    )
    # Base + seniority + two cash allowances = 2000, but only 10 was outside TFR.
    assert pay.outside_tfr == Decimal(".005")


_BASE = InpsSicknessBase(Decimal(1800), Decimal(0))
_THIRTEEN = Decimal(13)


def test_an_impiegata_of_a_whole_month() -> None:
    """(1800 + 1800 / 12) / 30 = 65 (c. 4 and c. 2)."""
    assert maternity_daily_base(_BASE, WorkerCategory.IMPIEGATO, _THIRTEEN) == (
        Decimal(65),
        True,
    )


def test_without_the_pay_before_the_base_is_computable_but_missing() -> None:
    """The fact is missing, the rule is not."""
    assert maternity_daily_base(None, WorkerCategory.QUADRO, _THIRTEEN) == (None, True)


def test_an_operaia_divides_by_her_days() -> None:
    """INPS circ. 10/1980 par. 2.4, the sickness base: 1800 / 24 + 150 / 25 = 81."""
    base = InpsSicknessBase(Decimal(1800), Decimal(0), paid_days=24)
    assert maternity_daily_base(base, WorkerCategory.OPERAIO, _THIRTEEN) == (
        Decimal(81),
        True,
    )


def test_a_partial_month_divides_by_the_days_worked() -> None:
    """900 / 15 + (1800 / 12) / 30 = 65, with the pay of a whole month."""
    base = InpsSicknessBase(
        Decimal(900), Decimal(0), paid_days=15, full_month_pay=Decimal(1800)
    )
    assert maternity_daily_base(base, WorkerCategory.IMPIEGATO, _THIRTEEN) == (
        Decimal(65),
        True,
    )


@pytest.mark.parametrize(
    "base",
    [
        _BASE,
        InpsSicknessBase(Decimal(900), Decimal(0), paid_days=15),
    ],
    ids=["operaia_without_days", "partial_month_without_whole_pay"],
)
def test_a_base_missing_its_facts_is_computable_but_unknown(
    base: InpsSicknessBase,
) -> None:
    """The rule exists: the missing days or whole pay are a missing fact."""
    category = (
        WorkerCategory.OPERAIO if base.paid_days is None else WorkerCategory.IMPIEGATO
    )
    assert maternity_daily_base(base, category, _THIRTEEN) == (None, True)


@pytest.mark.parametrize(
    ("category", "payments"),
    [(None, _THIRTEEN), (WorkerCategory.IMPIEGATO, None)],
    ids=["unknown_category", "no_payments"],
)
def test_without_category_or_payments_the_engine_cannot_compute(
    category: WorkerCategory | None, payments: Decimal | None
) -> None:
    """No category or no monthly payments: the run keeps its own pay."""
    assert maternity_daily_base(_BASE, category, payments) == (None, False)


def test_the_steps_outside_tfr_are_a_share_of_the_absence_base() -> None:
    """Of 1,900 + 100 of seniority, 50 out of the base: 2.5%."""
    chain = MonthlyPayChain(
        Decimal(1900), Decimal(100), (), seniority_outside_tfr=Decimal("0.5")
    )
    quota = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26))
    assert MonthPay(chain, quota, 1, Decimal(0)).outside_tfr == Decimal("0.025")
