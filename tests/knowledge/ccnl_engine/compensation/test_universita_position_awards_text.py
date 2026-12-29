"""University position pay and locally quantified awards in signed agreements."""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import BonusEvent
from ccnl_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import march_run

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_EP = "ELEVATA_PROFESSIONALITA"
_CATEGORY = WorkerCategory.IMPIEGATO


def test_ep_minimum_position_and_assignment_cessation() -> None:
    """2024 art. 88(6), p. 105: EUR 3,099 yearly inclusive of month 13.

    2008 art. 76(1-2), p. 53: every EP keeps the minimum on revocation;
    art. 75(6), p. 52: the locally assigned amount above it ends then.
    3,099 / 13 = 238.384615..., hence EUR 238.38 in March. A university
    assigning EUR 5,199 yearly pays a EUR 2,100 yearly excess: 2,100 / 12
    = EUR 175 monthly if its award is paid in twelve months.
    """
    plain = march_run(_ID, _EP, _CATEGORY)
    assigned = march_run(
        _ID,
        _EP,
        _CATEGORY,
        elements=(
            IndividualElement(
                "ep_assignment_excess", Decimal("175.00"), extra_months=False
            ),
        ),
    )
    assert [
        item.amount
        for item in plain.pay_items
        if item.kind == "fixed_allowance_earning" and "POSIZIONE_EP" in item.item_id
    ] == [Decimal("238.38")]
    assert assigned.period_gross - plain.period_gross == Decimal("175.00")


def test_local_awards_and_retained_hospital_differentials() -> None:
    """2008 art. 89 p. 63: award follows certified local results.

    2024 art. 19(1-3), p. 29: local bargaining sets the top-rating
    increase, at least 30% of the positive-rated average. For a local
    average of EUR 100, a university's EUR 30 increase produces EUR 130.
    Art. 120(2), p. 142: the same fund pays individual results. Art.
    120(4), p. 143 and art. 122(2), p. 145 retain acquired monthly
    differentials: the illustrative EUR 45 and EUR 80 are caller facts.
    """
    plain = march_run(_ID, "FUNZIONARIO", _CATEGORY)
    awarded = march_run(
        _ID,
        "FUNZIONARIO",
        _CATEGORY,
        BonusEvent(date(2026, 3, 10), Decimal("100.00")),
        BonusEvent(date(2026, 3, 11), Decimal("30.00")),
        elements=(
            IndividualElement("hospital_retained_differential", Decimal("45.00")),
        ),
    )
    ep = march_run(_ID, _EP, _CATEGORY)
    transferred = march_run(
        _ID,
        _EP,
        _CATEGORY,
        elements=(
            IndividualElement("hospital_retained_ep_position", Decimal("80.00")),
        ),
    )
    assert awarded.period_gross - plain.period_gross == Decimal("175.00")
    assert transferred.period_gross - ep.period_gross == Decimal("80.00")


def test_interim_results_and_professional_fees() -> None:
    """2024 art. 88(10), p. 105: interim result no more than 20%.

    For a position valued at EUR 6,000 yearly, the maximum result award
    is 6,000 * 20% = EUR 1,200. 2008 art. 71(3), p. 50 leaves the
    lawyer's fee and result-pay exclusion to the university regulation;
    EUR 250 is an illustrative fee the university reports as an event.
    """
    plain = march_run(_ID, _EP, _CATEGORY)
    awarded = march_run(
        _ID,
        _EP,
        _CATEGORY,
        BonusEvent(date(2026, 3, 15), Decimal("1200.00")),
        BonusEvent(date(2026, 3, 16), Decimal("250.00")),
    )
    assert awarded.period_gross - plain.period_gross == Decimal("1450.00")
