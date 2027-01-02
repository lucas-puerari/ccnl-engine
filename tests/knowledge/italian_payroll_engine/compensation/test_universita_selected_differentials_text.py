"""University individually awarded pay, signed 2008 and 2024 agreements.

The local administration supplies awards, selection dates and retained individual
amounts. The signed Annex G (printed p. 221, PDF p. 223) sets annual amounts.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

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


def _difference(level: str, *awards: IndividualElement) -> Decimal:
    """Compare a worker with and without the awarded elements.

    Returns:
        The difference before the statutory gross reduction.
    """
    plain = march_run(_ID, level, _CATEGORY)
    awarded = march_run(_ID, level, _CATEGORY, elements=awards)
    return gross_before_public_tfr(awarded) - gross_before_public_tfr(plain)


def test_local_responsibility_awards() -> None:
    """2008 art. 91(3-4), p. 64: 1,200 yearly within 1,033-5,165.

    Two thirds fixed = 800 yearly, paid locally as 800/12 = 66.67
    monthly; the remaining third, 400, follows positive evaluation.
    2024 art. 117(1), p. 139: 3,000 yearly ceiling, 3,000/12 = 250.
    """
    fixed = IndividualElement("responsibility_d", Decimal("66.67"), extra_months=False)
    plain = march_run(_ID, "FUNZIONARIO", _CATEGORY)
    evaluated = march_run(
        _ID,
        "FUNZIONARIO",
        _CATEGORY,
        BonusEvent(date(2026, 3, 10), Decimal(400)),
        elements=(fixed,),
    )
    assert gross_before_public_tfr(evaluated) - gross_before_public_tfr(
        plain
    ) == Decimal("466.67")
    assert _difference(
        "COLLABORATORE",
        IndividualElement("responsibility_coll", Decimal(250), extra_months=False),
    ) == Decimal(250)


def test_selected_differentials_and_thirteen_instalments() -> None:
    """2024 art. 86(1-3), p. 103 and Annex G p. 223 (image).

    Annex G gives 1,350 yearly for collaborators and 2,200
    for EP, each up to five awards. Two awards are 2,700/13 = 207.6923...
    and one EP award is 2,200/13 = 169.2307..., respectively. The caller
    reports the awarded monthly figure, not an automatic seniority step.
    """
    assert _difference(
        "COLLABORATORE",
        IndividualElement("selected_two", Decimal("207.69")),
    ) == Decimal("207.69")
    ep_award = IndividualElement("selected_ep", Decimal("169.23"))
    assert _difference("ELEVATA_PROFESSIONALITA", ep_award) == Decimal("169.23")
    extra = PayrollRun.thirteenth(2026, 3)
    without = commercio_run(
        run=extra,
        ccnl_id=_ID,
        level_code="ELEVATA_PROFESSIONALITA",
        category=_CATEGORY,
    )
    with_award = commercio_run(
        run=extra,
        ccnl_id=_ID,
        level_code="ELEVATA_PROFESSIONALITA",
        category=_CATEGORY,
        individual_elements=(ep_award,),
    )
    assert gross_before_public_tfr(with_award) - gross_before_public_tfr(
        without
    ) == Decimal("169.23")


@pytest.mark.parametrize(
    ("level", "monthly"), [("FUNZIONARIO", "119.23"), ("OPERATORE", "92.31")]
)
def test_other_annex_g_differentials(level: str, monthly: str) -> None:
    """Annex G PDF p. 223, art. 86: €1,550 / 13 or €1,200 / 13."""
    awarded = IndividualElement("annex_g_award", Decimal(monthly))
    assert _difference(level, awarded) == Decimal(monthly)


def test_retained_classification_difference_and_promotion_floor() -> None:
    """2024 art. 118(2-3), pp. 139-140: retain positive old-new gap.

    Example: old tabellare 2,100, new 2,050: 50 monthly remains.
    On promotion, old total 2,100 and new base 2,075: keep 25 monthly;
    it is absorbed by subsequent progressions, as stated by the caller.
    """
    assert _difference(
        "COLLABORATORE", IndividualElement("transition_gap", Decimal(50))
    ) == Decimal(50)
    assert _difference(
        "FUNZIONARIO", IndividualElement("promotion_floor", Decimal(25))
    ) == Decimal(25)
