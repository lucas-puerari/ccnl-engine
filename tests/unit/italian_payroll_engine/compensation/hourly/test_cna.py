"""Operai and impiegati of the Edilizia artigianato CCNL (CNA).

CCNL of 20 May 2025 (FENEAL text of 22 December 2025).  The operai are paid
by the hour (Art. 25 point 1, Art. 14: the monthly elements over 173), with
the 4.95% riposi annui of Art. 7 in cash and the 18.5% of Art. 21 accrued
with the Cassa Edile, 14.20% of the base withheld from the net (Allegato B);
both on the paga base and the ex contingenza (Art. 25 point 3), not on the
EDR.  The impiegati are paid 14 months (Art. 63 and 64), the operai 12.

March 2026.  Level 3 operaio, 173 hours: minimo 1,426.72, contingenza
517.85; base 1,944.57, riposi 96.26, Cassa Edile 359.75, accrual 276.13;
10 night hours at 28% (Art. 22): 1,944.57 / 173 x 0.28 x 10 = 31.47.
Level 7 impiegato hired in January 2020: three scatti of 16.73 = 50.19; 10
night hours at 34% (Art. 57) on Art. 48 nn. 1-4, 7 (the scatti, in the numbers
of the signed text, CNEL 224212 p. 68) and 8, without the EDR:
(2,218.96 + 534.28 + 50.19) / 173 x 0.34 x 10 = 55.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.category_months.rules import (
    with_category_months,
)
from italian_payroll_engine.inputs import (
    WorkerCategory,
)
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

pytestmark = [
    pytest.mark.legal_scenario,
    pytest.mark.census("edilizia-artigianato-cna"),
]

_CCNL = "edilizia-artigianato-cna"


@pytest.mark.parametrize(
    ("category", "rate"),
    [
        (WorkerCategory.OPERAIO, Decimal("0.40")),
        (WorkerCategory.IMPIEGATO, Decimal("0.47")),
    ],
    ids=["operaio", "impiegato"],
)
def test_night_overtime_by_category(category: WorkerCategory, rate: Decimal) -> None:
    """Art. 22 voce 9 for the operai, Art. 57 for the impiegati."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    (band,) = [
        b
        for b in rules.time_supplements.overtime_bands
        if "night" in b.applies_to_kinds and category in b.categories
    ]
    assert band.rate.value_at(date(2026, 3, 1)) == rate


@pytest.mark.parametrize(
    ("category", "months"),
    [
        (WorkerCategory.OPERAIO, Decimal(12)),
        (WorkerCategory.IMPIEGATO, Decimal(14)),
        (WorkerCategory.QUADRO, Decimal(14)),
    ],
    ids=["operaio", "impiegato", "quadro"],
)
def test_monthly_payments_by_category(
    category: WorkerCategory, months: Decimal
) -> None:
    """Tredicesima and premio annuo for the impiegati; the operai via the Cassa."""
    ccnl = with_category_months(load_ccnl(_CCNL), category)

    assert ccnl.parameters.additional_months.value_at(date(2026, 3, 1)) == months


@pytest.mark.parametrize(
    ("months", "single", "comporto", "rates"),
    [
        (12, 183, 274, (None, None)),
        (48, 274, 365, (Decimal("0.5"), None)),
        (80, 365, 456, (Decimal("0.75"), Decimal("0.5"))),
    ],
    ids=["two_years", "six_years", "above_six"],
)
def test_impiegato_sickness_bands_of_art_66(
    months: int, single: int, comporto: int, rates: tuple[Decimal | None, ...]
) -> None:
    """6 months in full; 9 with 3 at 50%; 12 with 3 at 75% and 3 at 50%."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    cumulation = rules.sickness_rules_by_category[WorkerCategory.IMPIEGATO].cumulation
    assert cumulation is not None
    band = cumulation.band_of(months)

    assert band.full_pay_days == 183
    assert band.single_comporto_days == single
    assert band.comporto_days == comporto
    assert (band.step_rate(200), band.step_rate(300)) == rates


def test_a_diaria_of_day_trips_only_needs_their_hourly_share() -> None:
    """No diaria on an overnight stay leaves the day trips to the hourly share."""
    with pytest.raises(ValidationError, match="day trips only"):
        TravelDailyShare(rate=Decimal("0.10"), base="pay", overnight_pays_none=True)
