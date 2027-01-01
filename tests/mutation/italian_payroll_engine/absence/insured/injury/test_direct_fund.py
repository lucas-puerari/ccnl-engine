"""Direct injury fund payments offset only the contractual top-up."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

import pytest

from italian_payroll_engine.absence.insured.injury.fund.rules import (
    direct_fund_issues,
    direct_fund_offset,
)
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.injury.services import injury_pay
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.fund.models import (
        DirectFundOffset,
    )
    from italian_payroll_engine.absence.insured.models import InjuryRules

pytestmark = pytest.mark.census("sistemazioni-idraulico-forestali-operai")

_DAY = date(2026, 3, 19)
_ON = date(2026, 3, 15)
_PAY = MonthPay(
    chain=MonthlyPayChain(base=Decimal(3000), seniority=Decimal(0), allowances=()),
    quota=DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
    extra_months=0,
    employee_rate=Decimal("0.0919"),
)
_Payment = Literal["ordinary", "surgery", "none"]


@pytest.fixture
def injury() -> InjuryRules:
    """Load the forest workers agreement.

    Returns:
        The bundled injury clause.
    """
    work = load_ccnl("sistemazioni-idraulico-forestali-operai").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    return work.insured_absence.injury


@pytest.fixture
def fund(injury: InjuryRules) -> DirectFundOffset:
    """Read the injury fund terms.

    Returns:
        The bundled direct fund limits.
    """
    assert injury.direct_fund_offset is not None
    return injury.direct_fund_offset


@pytest.mark.parametrize(
    ("decision", "prior", "insurer", "expected"),
    [
        (None, 0, 60, 0),
        ("none", 0, 60, 0),
        ("ordinary", 0, 60, 10),
        ("ordinary", 59, 75, 5),
        ("ordinary", 59, 80, 0),
        ("ordinary", 60, 60, 0),
        ("surgery", 60, 60, 10),
        ("surgery", 179, 60, 10),
        ("surgery", 180, 60, 0),
    ],
)
def test_fund_offset(
    fund: DirectFundOffset,
    decision: _Payment | None,
    prior: int,
    insurer: int,
    expected: int,
) -> None:
    """A 100 euro day is capped at 80 less INAIL and at 10."""
    event = WorkInjuryEvent(
        _ON, _DAY, direct_fund_payment=decision, direct_fund_days_by_year={2026: prior}
    )
    assert (
        direct_fund_offset(fund, event, _PAY, _DAY, {_DAY: Decimal(insurer)})
        == expected
    )


def test_fund_resets_at_new_year(fund: DirectFundOffset) -> None:
    """Do not offset earlier days or restart the limit at a new month."""
    before = date(2023, 12, 31)
    last = date(2024, 12, 31)
    new = date(2025, 1, 1)
    event = WorkInjuryEvent(before, new, direct_fund_payment="ordinary")
    shares = dict.fromkeys((before, last, new), Decimal(60))
    assert direct_fund_offset(fund, event, _PAY, before, shares) == 10
    assert direct_fund_offset(fund, None, _PAY, before, shares) == 0


def test_fund_rate_on_an_insured_rest_day(fund: DirectFundOffset) -> None:
    """The nominal contractual day is worth EUR 100 even on a rest day."""
    sunday = date(2026, 3, 22)
    wage = replace(
        _PAY,
        chain=replace(_PAY.chain, base=Decimal(2600)),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
    )
    event = WorkInjuryEvent(_ON, sunday, direct_fund_payment="ordinary")
    assert direct_fund_offset(fund, event, wage, _DAY, {sunday: Decimal(75)}) == 5


def test_only_confirmed_fund_payment_changes_top_up(injury: InjuryRules) -> None:
    """INAIL is 75 on 100 due; the fund offsets 5, so the top-up is 20."""

    def paid(event: WorkInjuryEvent) -> tuple[Decimal, Decimal]:
        result = injury_pay(
            _DAY,
            _DAY,
            _ON,
            _PAY,
            Decimal(160),
            Decimal(40),
            load_insured_absence_rates().injury,
            injury,
            event=event,
        )
        return result.indemnity, result.integration

    assert paid(WorkInjuryEvent(_ON, _DAY)) == (Decimal(75), Decimal(25))
    assert paid(WorkInjuryEvent(_ON, _DAY, direct_fund_payment="ordinary")) == (
        Decimal(75),
        Decimal(20),
    )


def test_unknown_payment_is_a_notice(fund: DirectFundOffset) -> None:
    """Only an applicable fund on an insured day asks for the fact."""
    unstated = WorkInjuryEvent(_ON, _DAY)
    (issue,) = direct_fund_issues(fund, unstated, _DAY, 1)
    assert not issue.blocks
    assert "direct_fund_payment" in issue.message
    assert direct_fund_issues(None, unstated, _DAY, 1) == ()
    assert direct_fund_issues(fund, unstated, date(2023, 12, 31), 1) == ()
    assert direct_fund_issues(fund, unstated, _DAY, 0) == ()
    denied = WorkInjuryEvent(_ON, _DAY, direct_fund_payment="none")
    assert direct_fund_issues(fund, denied, _DAY, 1) == ()


def test_invalid_fund_facts() -> None:
    """Reject wrong types or an invalid fund decision."""
    with pytest.raises(InvalidInputError, match="Invalid direct fund payment"):
        WorkInjuryEvent(_ON, _DAY, direct_fund_payment="yes")  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError, match="Expected counts by year"):
        WorkInjuryEvent(_ON, _DAY, direct_fund_days_by_year=1)  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError):
        WorkInjuryEvent(_ON, _DAY, direct_fund_days_by_year={2026: -1})


def _ordinary(start: date = _ON, end: date = _DAY) -> WorkInjuryEvent:
    return WorkInjuryEvent(start, end, direct_fund_payment="ordinary")


def test_each_insured_day_of_the_month_is_offset(fund: DirectFundOffset) -> None:
    """Two days of EUR 100 with INAIL 60: EUR 10 each."""
    next_day = date(2026, 3, 20)
    shares = {_DAY: Decimal(60), next_day: Decimal(60)}
    event = _ordinary(end=next_day)
    assert direct_fund_offset(fund, event, _PAY, _DAY, shares) == 20


def test_an_hourly_quota_values_the_hours_of_a_day(fund: DirectFundOffset) -> None:
    """EUR 2000 over 160 hours, 8 hours a day: EUR 100, 80 less 75 is 5."""
    hourly = replace(
        _PAY,
        chain=replace(_PAY.chain, base=Decimal(2000)),
        quota=DailyQuota(DailyDivisorMethod.BY_HOURLY, Decimal(160), Decimal(8)),
    )
    shares = {_DAY: Decimal(75)}
    assert direct_fund_offset(fund, _ordinary(), hourly, _DAY, shares) == 5


def test_the_agreed_share_is_part_of_the_day(fund: DirectFundOffset) -> None:
    """EUR 2700 and 300 agreed over 30 days: EUR 100, 80 less 75 is 5."""
    agreed = replace(
        _PAY,
        chain=replace(_PAY.chain, base=Decimal(2700)),
        agreed_share=Decimal(300),
    )
    shares = {_DAY: Decimal(75)}
    assert direct_fund_offset(fund, _ordinary(), agreed, _DAY, shares) == 5


def test_the_piecework_of_the_day_raises_its_wage(fund: DirectFundOffset) -> None:
    """EUR 100 and 5 of piecework: 80% is 84, less INAIL 75 is 9."""
    pieceworker = replace(_PAY, piecework={_DAY: Decimal(5)})
    shares = {_DAY: Decimal(75)}
    assert direct_fund_offset(fund, _ordinary(), pieceworker, _DAY, shares) == 9


def test_the_sixtieth_day_of_a_first_year_is_offset(fund: DirectFundOffset) -> None:
    """1 March 2026 is 59 days after 1 January, with no earlier counts."""
    first = date(2026, 1, 1)
    sixtieth = date(2026, 3, 1)
    shares = {sixtieth: Decimal(60)}
    event = _ordinary(first, sixtieth)
    assert direct_fund_offset(fund, event, _PAY, first, shares) == 10


def test_a_month_ending_on_the_first_day_of_the_fund_asks(
    fund: DirectFundOffset,
) -> None:
    """The fund pays from its first day included."""
    first = fund.effective_from
    unstated = WorkInjuryEvent(first, first)
    (issue,) = direct_fund_issues(fund, unstated, first, 1)
    assert issue.code == "injury_direct_fund_unstated"
    assert issue.capability == "workplace_injury"
    assert issue.blocks is False
