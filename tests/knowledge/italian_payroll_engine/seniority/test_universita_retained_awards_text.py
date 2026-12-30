"""University individually awarded differentials and retained personal pay.

The 2024 signed text prints Annex G as an image, so its figures are not
legible in the supplied extraction. The amounts listed in the census are
unverified; awards and retained balances are employer-reported facts.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
    march_run,
)

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_CATEGORY = WorkerCategory.IMPIEGATO


def _difference(level: str, element: IndividualElement) -> Decimal:
    """Compare a worker with and without the awarded element.

    Returns:
        The unreduced amount of the award or retained pay.
    """
    plain = march_run(_ID, level, _CATEGORY)
    awarded = march_run(_ID, level, _CATEGORY, elements=(element,))
    return gross_before_public_tfr(awarded) - gross_before_public_tfr(plain)


def _assert_selected_award(level: str, annual: int, awards: int, monthly: str) -> None:
    """Check a caller-selected award in an ordinary and extra month."""
    assert (Decimal(annual * awards) / 13).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    ) == Decimal(monthly)
    element = IndividualElement(f"selected_{level.lower()}", Decimal(monthly))
    assert _difference(level, element) == Decimal(monthly)
    extra = PayrollRun.thirteenth(2026, 3)
    base = commercio_run(run=extra, ccnl_id=_ID, level_code=level, category=_CATEGORY)
    paid = commercio_run(
        run=extra,
        ccnl_id=_ID,
        level_code=level,
        category=_CATEGORY,
        individual_elements=(element,),
    )
    assert gross_before_public_tfr(paid) - gross_before_public_tfr(base) == Decimal(
        monthly
    )


def test_selected_funzionari_awards_are_paid_in_thirteen_instalments() -> None:
    """2024 art. 86(1), p. 101: two awards in 13 instalments.

    Annex G p. 221 is an illegible image. The unverified census lists
    1,550 yearly; 2 * 1,550 / 13 = 238.4615, or 238.46 monthly.
    """
    _assert_selected_award("FUNZIONARIO", 1550, 2, "238.46")


def test_selected_operatori_awards_are_paid_in_thirteen_instalments() -> None:
    """2024 art. 86(1), p. 101: one award in 13 instalments.

    Annex G p. 221 is an illegible image. The unverified census lists
    1,200 yearly; 1,200 / 13 = 92.3077, or 92.31 monthly.
    """
    _assert_selected_award("OPERATORE", 1200, 1, "92.31")


def test_retained_ria_survives_area_progression() -> None:
    """2008 art. 83, p. 60 and 2024 art. 89(2), p. 106: acquired RIA stays.

    The employer states the acquired 65 EUR/month; promotion does not
    transfer this personal wage into the collective fund.
    """
    ria = IndividualElement("acquired_ria", Decimal(65))
    assert _difference("COLLABORATORE", ria) == Decimal(65)
    assert _difference("FUNZIONARIO", ria) == Decimal(65)


def test_hospital_transfer_keeps_acquired_differential() -> None:
    """2024 art. 120(4), p. 141: retain hospital-awarded differentials.

    The employer reports an acquired 130 EUR/month; no second award is
    created by the transfer.
    """
    kept = IndividualElement("hospital_acquired_differential", Decimal(130))
    assert _difference("FUNZIONARIO", kept) == Decimal(130)


def test_locally_agreed_shift_payment() -> None:
    """2024 art. 120(2)(c), p. 140: local fund finances shift conditions.

    Five shifts at an employer-reported 12 EUR each are 60 EUR, not a
    nationally fixed allowance.
    """
    ordinary = march_run(_ID, "OPERATORE", _CATEGORY)
    paid = march_run(
        _ID, "OPERATORE", _CATEGORY, BonusEvent(date(2026, 3, 10), Decimal(60))
    )
    assert paid.period_gross - ordinary.period_gross == Decimal(60)
