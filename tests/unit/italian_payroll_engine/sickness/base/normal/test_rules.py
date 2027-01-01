"""The part of the insurer indemnity for the normal pay (Logistica art. 63 A c. 14).

A month of 2000: minimum 1500, scatti 100, an individual increase of 200, and
200 of elements outside art. 61 c. 1 points 1 to 4 and 6.  The normal pay is
1800, nine tenths of the month.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.maternity.base.rules import maternity_offset
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import (
    InpsSicknessBase,
    SpettacoloSicknessBase,
)
from italian_payroll_engine.sickness.base.normal.rules import (
    counted_share,
    episode_share,
    insurer_ratei,
    monthly_share,
    normal_share,
)
from italian_payroll_engine.sickness.base.normal.types import CountedIndemnity
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

_NINE_TENTHS = Decimal("0.9")


def _allowance(code: str, **flags: bool) -> Allowance:
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": TimeSeries.model_validate({
            "periods": [{"valid_from": "2026-01-01", "valid_until": None, "value": "1"}]
        }),
        **flags,
    })


_CHAIN = MonthlyPayChain(
    base=Decimal(1500),
    seniority=Decimal(100),
    allowances=(
        (_allowance("SUPERMINIMO", individual=True), Decimal(200)),
        (_allowance("EPA"), Decimal(200)),
        (_allowance("PASTO", individual=True, in_kind=True), Decimal(50)),
        (_allowance("EDR", individual=True, absence_relevant=False), Decimal(70)),
    ),
)


def test_the_normal_pay_is_the_minimum_the_scatti_and_the_increases() -> None:
    """1800 of the 2000 an absence deducts."""
    assert normal_share(_CHAIN) == _NINE_TENTHS


def test_a_month_without_pay_counts_the_whole_indemnity() -> None:
    """No pay to divide: the share is one."""
    assert normal_share(MonthlyPayChain(Decimal(0), Decimal(0), ())) == 1


def test_an_impiegato_counts_a_thirtieth_of_the_pay_before() -> None:
    """1900 * 0.9 / 30 = 57 of a daily base of 76: three quarters."""
    stated = InpsSicknessBase(Decimal(1900), Decimal(0))

    assert counted_share(_CHAIN, stated, Decimal(76)) == Decimal("0.75")


def test_an_operaio_divides_by_the_days_paid() -> None:
    """1900 * 0.9 / 25 = 68.40 of 76: nine tenths."""
    stated = InpsSicknessBase(Decimal(1900), Decimal(0), paid_days=25)

    assert counted_share(_CHAIN, stated, Decimal(76)) == _NINE_TENTHS


def test_overtime_of_the_month_before_is_not_normal_pay() -> None:
    """2700 * 0.9 = 2430, over the 1800 of the month: 1800 / 30 = 60 of 120."""
    stated = InpsSicknessBase(Decimal(2700), Decimal(0))

    assert counted_share(_CHAIN, stated, Decimal(120)) == Decimal("0.5")


@pytest.mark.parametrize(
    ("stated", "rmgg"),
    [
        (None, Decimal(76)),
        (InpsSicknessBase(Decimal(1900), Decimal(0)), None),
        (InpsSicknessBase(Decimal(0), Decimal(0)), Decimal(0)),
    ],
    ids=["no-pay", "no-base", "zero-base"],
)
def test_without_a_base_the_share_is_of_the_monthly_pay(
    stated: InpsSicknessBase | None, rmgg: Decimal | None
) -> None:
    """The indemnity is then of the daily pay: no ratei to leave out."""
    assert counted_share(_CHAIN, stated, rmgg) == _NINE_TENTHS


_EPISODE = SicknessEpisode("S1", date(2026, 5, 4), date(2026, 5, 29))


def test_an_episode_reads_the_pay_it_states() -> None:
    """1900 * 0.9 / 30 = 57 of 76."""
    episode = replace(_EPISODE, inps_base=InpsSicknessBase(Decimal(1900), Decimal(0)))

    share = episode_share(
        episode, SicknessTerms(), _CHAIN, Decimal(76), CountedIndemnity.NORMAL_PAY
    )

    assert share == Decimal("0.75")


@pytest.mark.parametrize(
    "base",
    [None, SpettacoloSicknessBase(Decimal(1900), 25)],
    ids=["none", "spettacolo"],
)
def test_an_episode_without_a_general_base_takes_the_monthly_share(
    base: SpettacoloSicknessBase | None,
) -> None:
    """Nothing stated, or the pay of the last daily contributions."""
    episode = replace(_EPISODE, inps_base=base)

    share = episode_share(
        episode, SicknessTerms(), _CHAIN, Decimal(76), CountedIndemnity.NORMAL_PAY
    )

    assert share == _NINE_TENTHS


def test_a_maternity_without_a_stated_pay_leaves_the_ratei_out() -> None:
    """1400 of INPS on fourteen months: 1400 * 12 / 14 * 0.9 / 0.9 = 1200.

    With the pay of the month before stated the ratei are already out of the
    share: 1400 * 0.75 / 0.9 = 1166.67.
    """
    work = load_ccnl("logistica-trasporto-confetra").work_rules
    assert work is not None
    assert work.insured_absence is not None
    rules = work.insured_absence.maternity
    assert rules is not None
    pay = MonthPay(
        _CHAIN,
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        2,
        Decimal("0.1"),
    )
    stated = InpsSicknessBase(Decimal(1900), Decimal(0))
    insurer = Decimal(1400)

    assert round(maternity_offset(insurer, rules, pay, None, None), 2) == 1200
    assert round(
        maternity_offset(insurer, rules, pay, stated, Decimal(76)), 2
    ) == Decimal("1166.67")
    whole = rules.model_copy(update={"normal_pay_indemnity": False})
    assert round(maternity_offset(insurer, whole, pay, None, None), 2) == Decimal(
        "1555.56"
    )


@pytest.mark.parametrize(
    ("stated", "rmgg", "share"),
    [
        (InpsSicknessBase(Decimal(1500), Decimal(0)), Decimal(60), "0.8333333333"),
        (InpsSicknessBase(Decimal(2400), Decimal(0)), Decimal(100), "0.6666666667"),
        (InpsSicknessBase(Decimal(1500), Decimal(0), 25), Decimal(75), "0.8"),
        (None, Decimal(60), "1"),
        (InpsSicknessBase(Decimal(1500), Decimal(0)), None, "1"),
        (InpsSicknessBase(Decimal(0), Decimal(0)), Decimal(0), "1"),
    ],
    ids=["month", "overtime", "operaio", "no-pay", "no-base", "zero-base"],
)
def test_the_monthly_pay_counts_alone(
    stated: InpsSicknessBase | None, rmgg: Decimal | None, share: str
) -> None:
    """The month is 2000: 1500 / 30 = 50 of 60; of 2400 / 30 = 80, 66.67 of 100.

    An operaio of 25 days: 60 of 75.
    """
    assert round(monthly_share(_CHAIN, stated, rmgg), 10) == Decimal(share)


@pytest.mark.parametrize(
    ("counted", "share"),
    [(CountedIndemnity.WHOLE, "1"), (CountedIndemnity.MONTHLY_PAY, "0.8333333333")],
)
def test_the_part_the_ccnl_counts(counted: CountedIndemnity, share: str) -> None:
    """All of the indemnity, or the month."""
    episode = replace(_EPISODE, inps_base=InpsSicknessBase(Decimal(1500), Decimal(0)))

    part = episode_share(episode, SicknessTerms(), _CHAIN, Decimal(60), counted)

    assert round(part, 10) == Decimal(share)


def _terms(
    counted: CountedIndemnity = CountedIndemnity.MONTHLY_PAY,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    payments: str | None = "14",
) -> SicknessTerms:
    work = load_ccnl("autoscuole-unasca").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    clause = work.sickness_rules.model_copy(update={"counted_indemnity": counted})
    series = {
        "periods": [
            {"valid_from": "2026-01-01", "valid_until": None, "value": payments}
        ]
    }
    return SicknessTerms(
        rules=SickPayRules(inps=None, inps_cover=True, ccnl=clause),  # type: ignore[arg-type]
        category=category,
        monthly_payments=(
            None if payments is None else TimeSeries.model_validate(series)
        ),
    )


@pytest.mark.parametrize(
    ("stated", "terms", "share"),
    [
        (InpsSicknessBase(Decimal(1800), Decimal(0)), _terms(), "0.1"),
        (InpsSicknessBase(Decimal(3000), Decimal(0)), _terms(), "0.1111111111"),
        (
            InpsSicknessBase(Decimal(900), Decimal(0), 15, Decimal(1800)),
            _terms(),
            "0.1",
        ),
        (
            InpsSicknessBase(Decimal(1800), Decimal(0), 25),
            _terms(category=WorkerCategory.OPERAIO),
            "0.12",
        ),
        (InpsSicknessBase(Decimal(1800), Decimal(0)), _terms(payments="13"), "0.05"),
        (InpsSicknessBase(Decimal(1800), Decimal(0)), _terms(payments="12"), "0"),
        (InpsSicknessBase(Decimal(1800), Decimal(0)), _terms(payments=None), "0"),
        (
            InpsSicknessBase(Decimal(1800), Decimal(0)),
            _terms(CountedIndemnity.WHOLE),
            "0",
        ),
        (InpsSicknessBase(Decimal(1800), Decimal(0)), SicknessTerms(), "0"),
        (None, _terms(), "0"),
    ],
    ids=[
        "month",
        "overtime",
        "part-month",
        "operaio",
        "thirteen",
        "twelve",
        "unknown-payments",
        "no-clause",
        "no-rules",
        "no-pay",
    ],
)
def test_the_ratei_in_the_daily_base(
    stated: InpsSicknessBase | None, terms: SicknessTerms, share: str
) -> None:
    """Two twelfths of 1800 over 30 are 10 of a daily base of 100.

    Never of more than the month of 2000 (11.11); over 25 for an operaio (12).
    """
    episode = replace(_EPISODE, inps_base=stated)

    part = insurer_ratei(episode, terms, _CHAIN, Decimal(100))

    assert round(part, 10) == Decimal(share)


def test_the_ratei_need_the_daily_base() -> None:
    """Without the base of INPS the indemnity is of the daily pay alone."""
    stated = InpsSicknessBase(Decimal(1800), Decimal(0))
    episode = replace(_EPISODE, inps_base=stated)

    assert insurer_ratei(episode, _terms(), _CHAIN, None) == 0
