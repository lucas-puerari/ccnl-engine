"""Hand oracles: Unionchimica art. 29, the part left to who had five increments.

From C, 12.91, to D, 13.94: five increments of C are 64.55, five of D 69.70.
Promoted in month 130 of service, with five increments matured: the part left,
5.15, matures 24 months later, in month 154, not on the anniversary, month 144.
With four, 51.64, the fifth matures on the anniversary, month 120: 65.58; the
part left, up to 69.70, two years later.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.seniority.definitions.models import PromotionRepricing
from italian_payroll_engine.seniority.repricing.rules import promoted_seniority

_RULES = load_ccnl("chimica-affini-pmi-unionchimica").parameters.seniority_increments
_PROMOTED = date(2024, 9, 1)


@pytest.mark.parametrize(
    ("then", "now", "amount"),
    [
        (130, 153, "64.55"),
        (130, 154, "69.70"),
        (130, 250, "69.70"),
        (119, 119, "51.64"),
        (119, 120, "65.58"),
        (119, 143, "65.58"),
        (119, 144, "69.70"),
    ],
)
def test_the_part_left_after_a_promotion(then: int, now: int, amount: str) -> None:
    """Five increments restart the two years, four keep the anniversary."""
    assert promoted_seniority(
        _RULES,
        "D",
        SeniorityPromotion(_PROMOTED, "C"),
        SeniorityFact(then, _PROMOTED, SenioritySource.EMPLOYER_RECORDS),
        now,
        date(2026, 9, 1),
        worker_category=WorkerCategory.IMPIEGATO,
    ) == Decimal(amount)


def test_the_restart_is_of_a_part_left() -> None:
    """Without the count up to the maximum nothing is left to mature."""
    rule = _RULES.on_promotion
    assert rule is not None
    data = rule.model_dump() | {"up_to_maximum": False}
    with pytest.raises(ValidationError, match="the part up_to_maximum leaves"):
        PromotionRepricing.model_validate(data)
