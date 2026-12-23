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

from ccnl_engine.absence.insured.rules import MonthPay, maternity_offset
from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.compensation.models import Allowance
from ccnl_engine.sickness.base.inputs import InpsSicknessBase, SpettacoloSicknessBase
from ccnl_engine.sickness.base.normal.rules import (
    counted_share,
    episode_share,
    normal_share,
    ratei_share,
)
from ccnl_engine.sickness.base.normal.types import CountedIndemnity
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.sickness.term.rules import DailyQuota, SicknessTerms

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


_TENTH = Decimal("0.1")


@pytest.mark.parametrize(
    ("stated", "rmgg", "share"),
    [
        (InpsSicknessBase(Decimal(1500), Decimal(0)), Decimal(60), "0.9833333333"),
        (InpsSicknessBase(Decimal(2400), Decimal(0)), Decimal(100), "0.8466666667"),
        (InpsSicknessBase(Decimal(1500), Decimal(0), 25), Decimal(75), "0.98"),
        (None, Decimal(60), "1"),
        (InpsSicknessBase(Decimal(1500), Decimal(0)), None, "1"),
        (InpsSicknessBase(Decimal(0), Decimal(0)), Decimal(0), "1"),
    ],
    ids=["month", "overtime", "operaio", "no-pay", "no-base", "zero-base"],
)
def test_the_ratei_count_at_their_own_amount(
    stated: InpsSicknessBase | None, rmgg: Decimal | None, share: str
) -> None:
    """The rate is 10%, so nine tenths of the ratei; the month is 2000.

    1500 / 30 = 50 of 60, and 10 of ratei: (50 + 9) / 60.  Of 2400 / 30 = 80 the
    month is 66.67, the ratei 20: (66.67 + 18) / 100.  An operaio of 25 days:
    60 of 75 and 15 of ratei: (60 + 13.5) / 75.
    """
    assert round(ratei_share(_CHAIN, stated, rmgg, _TENTH), 10) == Decimal(share)


@pytest.mark.parametrize(
    ("counted", "share"),
    [
        (CountedIndemnity.WHOLE, "1"),
        (CountedIndemnity.MONTHLY_PAY_AND_RATEI, "0.9833333333"),
    ],
)
def test_the_part_the_ccnl_counts(counted: CountedIndemnity, share: str) -> None:
    """All of the indemnity, or the month and nine tenths of the ratei."""
    episode = replace(_EPISODE, inps_base=InpsSicknessBase(Decimal(1500), Decimal(0)))
    terms = SicknessTerms(employee_rate=_TENTH)

    part = episode_share(episode, terms, _CHAIN, Decimal(60), counted)

    assert round(part, 10) == Decimal(share)
