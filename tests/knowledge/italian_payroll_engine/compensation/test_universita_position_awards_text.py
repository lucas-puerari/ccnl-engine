"""University position pay and locally quantified awards in signed agreements."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
    march_run,
)

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_EP = "ELEVATA_PROFESSIONALITA"
_CATEGORY = WorkerCategory.IMPIEGATO


def test_ep_minimum_requires_declared_assignment() -> None:
    """2024 art. 88 cc. 4, 6, 11 PDF pp. 107-108: no assignment in probation.

    Art. 112 PDF pp. 136-137 calls position accessory, owed only on an
    appointment. EUR 3,099 / 13 = EUR 238.38 monthly, not EUR 238.38
    for every EP without an assignment. A EUR 2,100 annual local excess
    paid in twelve months is EUR 175 monthly, stated by the caller.
    """
    plain = march_run(_ID, _EP, _CATEGORY)
    assigned = march_run(
        _ID,
        _EP,
        _CATEGORY,
        roles=frozenset({"ep_assignment"}),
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
    ] == []
    assert [
        item.amount
        for item in assigned.pay_items
        if item.kind == "fixed_allowance_earning" and "POSIZIONE_EP" in item.item_id
    ] == [Decimal("238.38")]
    assert gross_before_public_tfr(assigned) - gross_before_public_tfr(
        plain
    ) == Decimal("413.38")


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
    assert gross_before_public_tfr(awarded) - gross_before_public_tfr(plain) == Decimal(
        "175.00"
    )
    assert gross_before_public_tfr(transferred) - gross_before_public_tfr(
        ep
    ) == Decimal("80.00")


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
