"""Employer-awarded local performance, project and welfare amounts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import BonusEvent, WelfareEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PublicEndOfService,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")
_D = Decimal
_DAY = date(2026, 3, 10)


def _run(
    *events: BonusEvent | WelfareEvent,
    part_time: bool = False,
    regime: PublicEndOfService = PublicEndOfService.TFR_INPS,
    level: str = "ISTRUTTORI",
) -> PeriodResult:
    """Use a local employee with an explicit INADEL regime.

    Returns:
        The March payroll including any selected awards.
    """
    return commercio_run(
        *events,
        ccnl_id="funzioni-locali-aran",
        level_code=level,
        employment_period=EmploymentPeriod(
            date(2000 if regime is PublicEndOfService.TFS else 2020, 1, 1)
        ),
        weekly_hours=WeeklyHours(_D(18)) if part_time else None,
        full_time_weekly_hours=WeeklyHours(_D(36)) if part_time else None,
        public_end_of_service=regime,
    )


@pytest.mark.parametrize(
    ("awards", "part_time", "expected"),
    [
        ((200, 300), False, "500"),  # Art. 59(2)(a-b), p. 82: two awards.
        ((400,), True, "400"),  # Art. 55(11), p. 79: 400, not 400 x 18/36.
        ((350, 150), False, "500"),  # Art. 48(2), p. 64: 500 x 30% = 150.
        ((300,), False, "300"),  # Art. 98(1)(c), p. 117: approved police award.
        ((225,), False, "225"),  # Art. 18(3), p. 28: host's approved award.
        ((180,), False, "180"),  # Art. 86(7), p. 108: example two weeks x 90.
        ((220,), False, "220"),  # Art. 87(5), p. 110: example two weeks x 110.
        ((240,), False, "240"),  # Art. 88(5), p. 111: example two weeks x 120.
        ((280,), False, "280"),  # Art. 89(3), p. 112: example two weeks x 140.
        ((600,), False, "600"),  # Art. 16(4), p. 26: evaluated award, not the pool.
        ((400,), False, "400"),  # Art. 16(5), p. 26: 8,000 x 20% x 3/12.
    ],
    ids=[
        "performance",
        "part-time",
        "top-performer",
        "road-safety",
        "shared-service",
        "kindergarten",
        "nursery",
        "school",
        "support",
        "eq-result",
        "eq-interim",
    ],
)
@pytest.mark.parametrize(
    "regime", [PublicEndOfService.TFR_INPS, PublicEndOfService.TFS], ids=["tfr", "tfs"]
)
def test_approved_awards_are_ordinary_taxable_pay(
    awards: tuple[int, ...], part_time: bool, expected: str, regime: PublicEndOfService
) -> None:
    """Post each award once, subject to ordinary tax and CPDEL but not INADEL."""
    events = tuple(
        BonusEvent(_DAY, _D(amount), tfr_relevant=False) for amount in awards
    )
    level = (
        "FUNZIONARI_EQ"
        if expected in {"600", "400"} and not part_time
        else "ISTRUTTORI"
    )
    before = _run(part_time=part_time, regime=regime, level=level)
    after = _run(*events, part_time=part_time, regime=regime, level=level)
    assert [i.amount for i in after.pay_items if i.kind == "bonus_earning"] == list(
        map(_D, awards)
    )
    _assert_ordinary_award_bases(before, after, _D(expected))


def _assert_ordinary_award_bases(
    before: PeriodResult, after: PeriodResult, gross: Decimal
) -> None:
    """Apply ordinary IRPEF and CPDEL without enlarging the INADEL base."""
    assert after.paid_gross - before.paid_gross == gross
    prior = {c.name: c for c in before.contribution_breakdown.components}
    current = {c.name: c for c in after.contribution_breakdown.components}
    assert current["ivs_employee"].base - prior["ivs_employee"].base == gross
    ina = {name for name in prior if name.startswith(("tfs_", "tfr_"))}
    assert ina
    assert all(current[name] == prior[name] for name in ina)
    extra_contributions = (
        after.contribution_breakdown.employee - before.contribution_breakdown.employee
    )
    assert (
        after.closing_state.cash.earnings.taxable
        - before.closing_state.cash.earnings.taxable
        == gross - extra_contributions
    )


@pytest.mark.parametrize(
    ("level", "amount"),
    [
        pytest.param("ISTRUTTORI", "72", id="external-duty"),  # 9 days x 8
        pytest.param("ISTRUTTORI", "24", id="external-floor"),  # 12 days x 2
        pytest.param("ISTRUTTORI", "30", id="working-conditions"),  # 6 days x 5
        pytest.param("ISTRUTTORI", "45", id="working-conditions-cap"),  # 3 days x 15
        pytest.param("ISTRUTTORI", "120", id="responsibility"),  # 1,440 / 12
        pytest.param("ISTRUTTORI", "250", id="responsibility-ordinary"),  # 3,000 / 12
        pytest.param(
            "FUNZIONARI_EQ", "333.33", id="responsibility-upper"
        ),  # 4,000 / 12
        pytest.param("ISTRUTTORI", "200", id="police-instructor"),  # 2,400 / 12
        pytest.param("FUNZIONARI_EQ", "300", id="police-functionary"),  # 3,600 / 12
        # 2022-2024 Art. 49(1), p. 65: 22 days x a local increase of 1.00.
        pytest.param("ISTRUTTORI", "22", id="blind-switchboard"),
        # Art. 17(1)(h), pp. 27-28: a lawyer's fee settled at 1,500.
        pytest.param("FUNZIONARI_EQ", "1500", id="statutory-incentive"),
    ],
)
@pytest.mark.parametrize(
    "regime", [PublicEndOfService.TFR_INPS, PublicEndOfService.TFS], ids=["tfr", "tfs"]
)
def test_approved_duty_allowances_charge_only_the_awarded_pay(
    level: str, amount: str, regime: PublicEndOfService
) -> None:
    """Post the approved accessory instalment or eligible days, not the ceiling."""
    gross = _D(amount)
    before = _run(level=level, regime=regime)
    after = _run(
        BonusEvent(_DAY, gross, tfr_relevant=False), level=level, regime=regime
    )
    assert [i.amount for i in after.pay_items if i.kind == "bonus_earning"] == [gross]
    _assert_ordinary_award_bases(before, after, gross)


def test_approved_exempt_benefit_is_non_cash() -> None:
    """Art. 45(1), p. 61: two EUR 60 eligible education benefits cost EUR 120."""
    base = _run()
    result = _run(WelfareEvent(_DAY, _D(2 * 60)))
    assert [i.amount for i in result.pay_items if i.kind == "welfare_item"] == [_D(120)]
    assert result.paid_gross == base.paid_gross
    assert result.contribution_breakdown == base.contribution_breakdown
    assert (
        result.closing_state.cash.earnings.taxable
        == base.closing_state.cash.earnings.taxable
    )
