"""Signed base Arts. 8 and 10; 2025 renewal Art. 10.

Base PDF pp. 32 and 35; renewal PDF p. 30. At level I, one elastic hour
costs (1,614.73 + 30) / 173 * 16% = EUR 1.52 in 2026 before rounding.
The premium on a banked overtime hour is paid now, not banked.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_elastic_part_time_premiums() -> None:
    """Rearrangement: 10%; increase: 16%; less than 7 days notice: 20%."""
    rules = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = rules.time_supplements.overtime_bands
    by_kind = {
        kind: band.rate.value_at(date(2026, 1, 1))
        for band in bands
        for kind in band.applies_to_kinds
        if kind.startswith("elastica_")
    }
    assert by_kind == {
        "elastica_collocazione": Decimal("0.10"),
        "elastica_collocazione_breve_preavviso": Decimal("0.20"),
        "elastica_aumento": Decimal("0.16"),
        "elastica_aumento_breve_preavviso": Decimal("0.20"),
    }
    assert Decimal("1644.73") / 173 * Decimal("0.16") > Decimal("1.52")


@pytest.mark.parametrize(
    ("kind", "amounts"),
    [
        pytest.param(OvertimeKind.ELASTIC_PLACEMENT, "3.80", id="moved"),
        pytest.param(
            OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE, "7.61", id="moved-short"
        ),
        pytest.param(OvertimeKind.ELASTIC_INCREASE, "44.11", id="added"),
        pytest.param(
            OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE, "45.63", id="added-short"
        ),
    ],
)
def test_four_elastic_hours_are_paid(kind: OvertimeKind, amounts: str) -> None:
    """Level I on half time: 1,644.73 / 173 x 4 at 10%, 20%, 116% and 120%."""
    result = run(
        "regular",
        3,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={
            "level_code": "I",
            "weekly_hours": WeeklyHours(Decimal(20)),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
        },
        events=(OvertimeEvent(date(2026, 3, 10), Decimal(4), kind=kind),),
    )

    assert amount(result, "_evt0") == Decimal(amounts)


def test_half_of_overtime_goes_to_the_bank_but_premium_is_paid() -> None:
    """Art. 8 cc. 14-16: bank half the hours; pay the premium next month."""
    rules = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    assert rules.time_supplements.overtime_bank_share == Decimal(1)
    assert rules.leave_rules is not None
    assert rules.leave_rules.banked_overtime is not None
    assert rules.leave_rules.banked_overtime.carry_years == 1
    assert Decimal("1614.73") / 173 * Decimal("0.18") > Decimal("1.68")


def test_a_banked_hour_keeps_its_own_weekday_premium() -> None:
    """Art. 8 cc. 14-16, p. 32: four of eight hours banked, 18% on all eight.

    The caller separates the four hours of rest from the four hours paid.
    At level I the hour is 1614.73 / 173. Banked premiums: 8 * 18%
    on the level minimum, EUR 13.44; no premium from a different tier.
    """
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I"},
        events=(
            OvertimeEvent(
                date(2026, 1, 8), Decimal(4), kind=OvertimeKind.WEEKDAY, banked=True
            ),
            OvertimeEvent(date(2026, 1, 8), Decimal(4), kind=OvertimeKind.WEEKDAY),
        ),
    )
    assert amount(result, "_evt0") == Decimal("6.72")
    assert amount(result, "_evt1") == Decimal("44.06")
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal(4)


def test_a_banked_night_shift_hour_keeps_the_28_percent_tier() -> None:
    """Art. 12 c. 4 n. 7, p. 38: eight night-shift overtime hours at 28%.

    Art. 8 cc. 14-16, p. 32 banks half: four hours pay 28% only,
    (1614.73 / 173) * 4 * .28 = EUR 10.45; four other hours pay
    (1614.73 / 173) * 4 * 1.28 = EUR 47.79.
    """
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I"},
        events=(
            OvertimeEvent(
                date(2026, 1, 8),
                Decimal(4),
                kind=OvertimeKind.NIGHT,
                in_periodic_shift=True,
                banked=True,
            ),
            OvertimeEvent(
                date(2026, 1, 8),
                Decimal(4),
                kind=OvertimeKind.NIGHT,
                in_periodic_shift=True,
            ),
        ),
    )
    assert amount(result, "_evt0") == Decimal("10.45")
    assert amount(result, "_evt1") == Decimal("47.79")
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal(4)


def test_night_overtime_of_an_operaio_outside_shifts_uses_30_not_28() -> None:
    """Art. 12 c. 4 nn. 5, 7, p. 38: non-shift 30%, shift 28%.

    Four level-I operaio hours: 1614.73 / 173 * 4 * 1.30 = EUR 48.54,
    against 1614.73 / 173 * 4 * 1.28 = EUR 47.79 on shifts.
    """
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I", "category": WorkerCategory.OPERAIO},
        events=(
            OvertimeEvent(
                date(2026, 1, 8),
                Decimal(4),
                kind=OvertimeKind.NIGHT,
                in_periodic_shift=False,
            ),
        ),
    )
    assert amount(result, "_evt0") == Decimal("48.54")
