"""Hand oracle: increments priced at the month each one matured.

Multiservizi art. 22: each scatto is 6.25% of the tabellare "in vigore al
momento della maturazione dello scatto" plus EUR 279.60, kept at later
tranches.  Level 2 amounts: 61.18 (July 2021), 62.43 (July 2022), 64.30
(July 2023), 65.55 (July 2024), 66.18 (July 2025).
"""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.seniority.definitions.models import (
    PromotionRepricing,
    RaisedMaximum,
)
from italian_payroll_engine.seniority.inputs import (
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.seniority.maturation.rules import matured_amount
from italian_payroll_engine.seniority.models import SeniorityIncrements
from italian_payroll_engine.seniority.repricing.rules import promoted_seniority
from italian_payroll_engine.seniority.rules import _seniority_amount

_RULES = load_ccnl("multiservizi-anip").parameters.seniority_increments


def _amount(level: str, count: int, as_of: date, months: int | None) -> Decimal:
    return _seniority_amount(
        _RULES,
        level,
        count,
        as_of,
        worker_category=WorkerCategory.IMPIEGATO,
        is_apprentice=False,
        seniority_months=months,
    )


@pytest.mark.parametrize(
    ("as_of", "months", "count", "expected"),
    [
        # One scatto due in August 2024 (24 months): the July 2024 amount.
        (date(2024, 8, 1), 24, 1, "65.55"),
        # The same scatto in March 2026 keeps 65.55, not 66.18.
        (date(2026, 3, 1), 43, 1, "65.55"),
        # Three scatti in March 2026, due in Mar 2024 (64.30), Mar 2026
        # (66.18) and, from 2022, Mar 2022 (61.18): 191.66.
        (date(2026, 3, 1), 72, 3, "191.66"),
        # Due in June 2022 and June 2024, each before the July tranche:
        # 61.18 + 64.30.
        (date(2024, 6, 1), 48, 2, "125.48"),
        # Due in January 2020, before the series: the first amount, 61.18.
        (date(2022, 1, 1), 48, 2, "122.36"),
    ],
)
def test_each_scatto_keeps_the_amount_of_its_month(
    as_of: date, months: int, count: int, expected: str
) -> None:
    """Every scatto at the tranche of the month it started."""
    assert _amount("2", count, as_of, months) == Decimal(expected)


def test_without_the_service_every_scatto_takes_the_run_amount() -> None:
    """Unknown months: 2 x 66.18 in March 2026."""
    assert _amount("2", 2, date(2026, 3, 1), None) == Decimal("132.36")


def test_a_ccnl_without_the_clause_prices_at_the_run() -> None:
    """The same rules without the flag: 2 x 66.18 with 48 months."""
    rules = _RULES.model_copy(update={"priced_at_maturation": False})
    assert _seniority_amount(
        rules,
        "2",
        2,
        date(2026, 3, 1),
        worker_category=WorkerCategory.IMPIEGATO,
        is_apprentice=False,
        seniority_months=48,
    ) == Decimal("132.36")


def test_first_cadence_and_cadence_set_the_months() -> None:
    """First at 12 months then every 6: due 2 and 8 months before May."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2025, 1, 1),
                valid_until=date(2025, 6, 1),
                value=Decimal(10),
            ),
            ValidityPeriod(
                valid_from=date(2025, 6, 1), valid_until=None, value=Decimal(20)
            ),
        )
    )
    # 14 months on 1 August 2025: due at 12 (June, 20) and at 18 (not yet).
    assert matured_amount(
        series, 1, date(2025, 8, 1), seniority_months=14, first_cadence=12, cadence=6
    ) == Decimal(20)
    # 20 months on 1 August 2025: due at 12 (December 2024, before the
    # series: 10) and at 18 (June 2025: 20).
    assert matured_amount(
        series, 2, date(2025, 8, 1), seniority_months=20, first_cadence=12, cadence=6
    ) == Decimal(30)
    # Due at 12 in May 2025 (10) and at 18 in November 2025 (20).
    assert matured_amount(
        series, 2, date(2025, 11, 1), seniority_months=18, first_cadence=12, cadence=6
    ) == Decimal(30)


def test_operai_quota_is_the_fixed_sector_amount() -> None:
    """Operaio level 6 at 60 months: one quota of 82.99."""
    assert _seniority_amount(
        _RULES,
        "6",
        1,
        date(2026, 3, 1),
        worker_category=WorkerCategory.OPERAIO,
        is_apprentice=False,
        seniority_months=60,
    ) == Decimal("82.99")


_MARCH_2026 = date(2026, 3, 1)


def _promoted(
    level: str,
    passages: tuple[tuple[str, int], ...],
    now: int,
    rules: SeniorityIncrements = _RULES,
) -> Decimal:
    """Return the seniority in March 2026 at ``now`` months of service.

    Args:
        level: Level of the run.
        passages: Each level left with the months of service on the day.
        now: Months of service on the first of March 2026.
        rules: Seniority rules of the CCNL.

    Returns:
        The monthly amount.
    """
    promotion = None
    for left, months in passages:
        year, month = divmod(2026 * 12 + 2 - now + months, 12)
        promotion = SeniorityPromotion(date(year, month + 1, 1), left, promotion)
    assert promotion is not None
    return promoted_seniority(
        rules,
        level,
        promotion,
        SeniorityFact(now, _MARCH_2026, SenioritySource.EMPLOYER_RECORDS),
        now,
        _MARCH_2026,
        worker_category=WorkerCategory.IMPIEGATO,
    )


@pytest.mark.parametrize(
    ("level", "passages", "now", "amount"),
    [
        # Level 5 of March 2022 and March 2024, level 6 of March 2026:
        # 73.60 + 77.62 + 95.22.
        ("6", (("5", 50),), 72, "246.44"),
        # A month earlier for the service, none since: due in April 2022
        # and April 2024, 73.60 + 77.62.
        ("6", (("5", 50),), 71, "151.22"),
        # One at each level: 68.79 of March 2022 at level 4, 77.62 of
        # March 2024 at level 5, 95.22.
        ("6", (("4", 30), ("5", 50)), 72, "241.63"),
        # Two promotions and no scatto between: both of level 4,
        # 68.79 + 72.46.
        ("6", (("4", 50), ("5", 60)), 71, "141.25"),
    ],
    ids=["one", "none-since", "one-at-each-level", "none-between"],
)
def test_promotion_keeps_the_matured_scatti_fixed(
    level: str, passages: tuple[tuple[str, int], ...], now: int, amount: str
) -> None:
    """Each scatto at the level and at the tranche it matured at."""
    rule = _RULES.on_promotion
    assert rule is not None
    assert rule.kept_fixed
    assert not rule.at_next_increment
    assert _promoted(level, passages, now) == Decimal(amount)


@pytest.mark.parametrize(
    ("category", "kept"),
    [
        (WorkerCategory.IMPIEGATO, True),
        (WorkerCategory.QUADRO, True),
        (WorkerCategory.OPERAIO, False),
        (None, False),
    ],
)
def test_the_scatti_are_kept_for_the_named_categories_only(
    category: WorkerCategory | None, kept: bool
) -> None:
    """Art. 22: the text on the passage of level is of the impiegati."""
    rule = _RULES.on_promotion
    assert rule is not None
    assert rule.keeps_matured(category) is kept


def test_without_named_categories_the_rule_is_for_everybody() -> None:
    """No category named: kept for all, or for none without a way to keep."""
    rule = _RULES.on_promotion
    assert rule is not None
    everybody = rule.model_copy(update={"categories": None})
    assert everybody.keeps_matured(None)
    assert everybody.keeps_matured(WorkerCategory.OPERAIO)
    assert not everybody.model_copy(update={"kept_fixed": False}).keeps_matured(None)
    assert everybody.model_copy(
        update={"kept_fixed": False, "at_next_increment": True}
    ).keeps_matured(None)


_AUTOSCUOLE = load_ccnl("autoscuole-unasca").parameters.seniority_increments


@pytest.mark.parametrize(
    ("level", "origin", "then", "now", "amount"),
    [
        # 2 x 14.98, nothing since: the biennium of month 48 is already there.
        ("4", "3", 50, 71, "29.96"),
        # The third at month 72, of level 4: 29.96 + 16.01.
        ("4", "3", 50, 72, "45.97"),
        # 29.96 + 3 x 16.01 = 77.99, then up to 5 x 16.01.
        ("4", "3", 50, 120, "77.99"),
        ("4", "3", 50, 144, "80.05"),
        # Five of level 4, 80.05, are more than five of level 3, 74.90.
        ("3", "4", 120, 168, "80.05"),
    ],
    ids=["none-since", "third", "fifth", "the-rest", "lower-level"],
)
def test_the_amount_kept_counts_in_fractions(
    level: str, origin: str, then: int, now: int, amount: str
) -> None:
    """Autoscuole art. 17 c. 5: 14.98 at level 3, 16.01 at level 4."""
    assert _promoted(level, ((origin, then),), now, _AUTOSCUOLE) == Decimal(amount)


def test_the_maximum_counts_increments_kept() -> None:
    """Without the amounts kept there is nothing to count up to the maximum."""
    rule = _AUTOSCUOLE.on_promotion
    assert rule is not None
    data = rule.model_dump() | {"kept_fixed": False}
    with pytest.raises(ValidationError, match="kept_fixed keeps"):
        PromotionRepricing.model_validate(data)


@pytest.mark.parametrize(
    ("previous", "amount"),
    [(1, "21"), (2, "20")],
    ids=["the-second-is-past-the-old-maximum", "both-within-it"],
)
def test_an_increment_past_a_raised_maximum_starts_no_earlier(
    previous: int, amount: str
) -> None:
    """Two increments matured in 2025 at 10; one past the raise is of 2026, 11."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2025, 1, 1),
                valid_until=date(2026, 1, 1),
                value=Decimal(10),
            ),
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(11)
            ),
        )
    )
    raised = RaisedMaximum(previous_count=previous, raised_on=date(2026, 1, 1))

    total = matured_amount(
        series,
        2,
        date(2026, 3, 1),
        seniority_months=14,
        first_cadence=1,
        cadence=1,
        raised=raised,
    )

    assert total == Decimal(amount)
