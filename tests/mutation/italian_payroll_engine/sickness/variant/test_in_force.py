"""RSA AIOP, CCNL of 10 December 2026: the rules in force from 11 December.

Level C, 1,419.80 a month by 26: 54.61 a day.  An episode of nine working
days, three of carenza and six more, no INPS share without a category.
November (2012 art. 39 a: "il 100% della retribuzione globale netta"):
3 x 54.6077 = 163.82 and 6 x 54.6077 = 327.65.  December (art. 43, p. 30:
90% for days 1-17): 147.44 and 294.89.  Holiday work: 8 November hours
at 15% of 1,419.80 / 173, 9.85; from 11 December 17.82 a turn beyond half
its hours, 8.91 up to half (art. 60, p. 39).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.variant.rules import with_sickness_in_force
from italian_payroll_engine.working_time.inputs import HolidayWorkEvent
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.mutation.italian_payroll_engine.sickness.test_handlers import _req, _sick


def _aiop(month: int, *events: object) -> dict[str, Decimal]:
    result = calculate_period(
        _req(month, *events, slug="rsa-aiop", level="C", category=None),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return _sick(result)


@pytest.mark.census("rsa-aiop")
@pytest.mark.parametrize(
    ("month", "first", "last", "carenza", "integration"),
    [
        (11, date(2026, 11, 2), date(2026, 11, 11), "163.82", "327.65"),
        (12, date(2026, 12, 14), date(2026, 12, 23), "147.44", "294.89"),
    ],
)
def test_the_sickness_rules_of_the_month(
    month: int, first: date, last: date, carenza: str, integration: str
) -> None:
    """The 2012 rules to November, those of art. 43 in December."""
    paid = _aiop(month, sickness_episode("c", first, last))

    assert paid["crnz"] == Decimal(carenza)
    assert paid["intg"] == Decimal(integration)


@pytest.mark.census("rsa-aiop")
@pytest.mark.parametrize(
    ("month", "event", "amount"),
    [
        (11, HolidayWorkEvent(date(2026, 11, 1), hours=Decimal(8)), "9.85"),
        (
            12,
            HolidayWorkEvent(date(2026, 12, 25), shifts=1, service="over_half_shift"),
            "17.82",
        ),
        (
            12,
            HolidayWorkEvent(date(2026, 12, 26), shifts=1, service="half_shift"),
            "8.91",
        ),
    ],
)
def test_the_holiday_allowance(
    month: int, event: HolidayWorkEvent, amount: str
) -> None:
    """15% an hour before the effects, a fixed amount a turn after."""
    assert _aiop(month, event) == {"evt0": Decimal(amount)}


def _rules(rate: str) -> SicknessRules:
    return SicknessRules(
        carenza_integration_rate=Decimal(rate), full_pay_integration_rate=Decimal(1)
    )


def test_in_force_picks_the_last_change_of_the_day() -> None:
    """Before the first change the rules themselves, without the changes."""
    rules = SicknessRules.model_validate({
        **_rules("0.5").model_dump(),
        "changes": [
            {"valid_from": date(2026, 12, 11), "rules": _rules("0.9")},
            {"valid_from": date(2027, 6, 1), "rules": _rules("1")},
        ],
    })

    assert rules.in_force(date(2026, 12, 10)) == _rules("0.5")
    assert rules.in_force(date(2026, 12, 11)) == _rules("0.9")
    assert rules.in_force(date(2027, 6, 1)) == _rules("1")


@pytest.mark.parametrize(
    "days",
    [
        (date(2027, 1, 1), date(2026, 12, 11)),
        (date(2026, 12, 11), date(2026, 12, 11)),
    ],
)
def test_changes_are_distinct_and_in_order(days: tuple[date, ...]) -> None:
    """Out of order or twice the same day: refused."""
    with pytest.raises(ValueError, match="distinct, in date order"):
        SicknessRules.model_validate({
            **_rules("0.5").model_dump(),
            "changes": [
                {"valid_from": d, "rules": _rules("0.9").model_dump()} for d in days
            ],
        })


def test_a_change_does_not_change_again() -> None:
    """The changes of a change are refused: one list per rule."""
    nested = {
        **_rules("0.9").model_dump(),
        "changes": [
            {"valid_from": date(2028, 1, 1), "rules": _rules("1").model_dump()}
        ],
    }
    with pytest.raises(ValueError, match="change once"):
        SicknessRules.model_validate({
            **_rules("0.5").model_dump(),
            "changes": [{"valid_from": date(2027, 1, 1), "rules": nested}],
        })


def test_a_ccnl_without_rules_or_changes_is_kept() -> None:
    """No work rules, or rules without changes: the same CCNL."""
    ccnl = load_ccnl("commercio-confcommercio")
    bare = ccnl.model_copy(update={"work_rules": None})
    december = PeriodId(year=2026, month=12)

    assert with_sickness_in_force(bare, december) is bare
    assert with_sickness_in_force(ccnl, december) is ccnl


def test_the_rules_by_category_and_of_apprentices_change_too() -> None:
    """Every rule of the CCNL takes the change of the month, by level too."""
    ccnl = load_ccnl("rsa-aiop")
    work = ccnl.work_rules
    assert work is not None
    general = work.sickness_rules
    assert general is not None
    ccnl = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "apprentice_sickness_rules": general,
                    "sickness_rules_by_category": {WorkerCategory.IMPIEGATO: general},
                    "sickness_rules_by_level": {"A": general},
                }
            )
        }
    )

    found = with_sickness_in_force(ccnl, PeriodId(year=2027, month=1)).work_rules
    assert found is not None
    changed = general.in_force(date(2027, 1, 31))
    assert found.sickness_rules == changed
    assert found.apprentice_sickness_rules == changed
    assert found.sickness_rules_by_category == {WorkerCategory.IMPIEGATO: changed}
    assert found.sickness_rules_by_level == {"A": changed}
    assert changed.carenza_integration_rate == Decimal("0.9")


def test_the_net_cap_and_the_injury_top_up() -> None:
    """Art. 43: days 18-180 of the net pay, an injury 100% net to day 180."""
    ccnl = with_sickness_in_force(load_ccnl("rsa-aiop"), PeriodId(year=2026, month=12))
    work = ccnl.work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.net_basis
    assert [(b.day_from, b.gross_basis) for b in rules.day_bands] == [
        (4, True),
        (18, False),
    ]
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    assert injury.net_basis
    assert [(b.day_from, b.rate) for b in injury.integration_bands] == [
        (4, Decimal(1)),
        (181, Decimal(0)),
    ]
