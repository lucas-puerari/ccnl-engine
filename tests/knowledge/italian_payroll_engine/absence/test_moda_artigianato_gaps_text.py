"""Signed 16 July 2024 definitive text, arts. 68 and 109 (PDF pp. 94, 127)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "tessile-moda-artigianato-confartigianato"
pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")


def _sickness(last: int) -> CalculationDecision:
    """Calculate March sickness for a textile level 3 worker.

    Returns:
        The sickness decision for the episode.
    """
    base = InpsSicknessBase(
        theoretical_pay=Decimal("1551.03"), recurring_annual=Decimal(0)
    )
    event = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, last), inps_base=base)
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        events=(event,),
        employment={"level_code": "3", "category": WorkerCategory.OPERAIO},
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    return decision


def test_textile_operai_waiting_days() -> None:
    """Seven days yield zero waiting pay; eight yield 3 x 1551.03/26 x 80%."""
    assert _sickness(8).inputs["carenza_pay"] == Decimal(0)
    assert _sickness(9).inputs["carenza_pay"] == Decimal("143.18")


def test_textile_operai_gross_band() -> None:
    """Day four target is 1551.03/26 x 80%, less INPS without gross-up."""
    decision = _sickness(5)
    # The EUR 47.72 target less EUR 29.83 INPS leaves EUR 17.89.
    assert decision.amount == Decimal("47.72")
    assert decision.inputs["employer_integration"] == Decimal("17.89")


def test_textile_operai_retroactive_full_pay() -> None:
    """Waiting pay at 21 days is 143.18; at 22 days, 3 x 1551.03/26 = 178.97."""
    assert _sickness(22).inputs["carenza_pay"] == Decimal("143.18")
    assert _sickness(23).inputs["carenza_pay"] == Decimal("178.97")


def test_certified_disability_retention() -> None:
    """Art. 97 p. 116: 365 + 90 days of protection, not additional pay."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    sickness = work.sickness_rules
    assert sickness is not None
    (window,) = sickness.comporto_windows
    assert (window.comporto_days, window.window_months) == (365, 21)
    assert sickness.disabled_comporto_days == 455
    assert sickness.full_from_first_day_until == 180


def test_confirmed_apprentice_net_cap() -> None:
    """The confirmed worker cannot keep a net premium from lower contributions."""
    employment = {"level_code": "3", "category": WorkerCategory.OPERAIO}
    hired = date(2021, 1, 1)
    qualified = run("regular", 3, ccnl=_AGREEMENT, hired=hired, employment=employment)
    capped = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        hired=hired,
        employment={
            **employment,
            "contract_type": Apprentice(
                62,
                programme_months=60,
                training_ends_on=date(2025, 12, 31),
            ),
        },
    )
    # Ordinary gross: 1,551.03 + 2 x 8.26. Uncapped: 1,551.03 + 2 x 5.16.
    # Cap: 1,567.55 x (1 - 9.19%) / (1 - 5.84%) = 1,511.78.
    assert qualified.period_gross == Decimal("1567.55")
    assert capped.period_gross == Decimal("1511.78")
