"""Leave rules of a worker category (Pelli art. 94: the impiegati's fifth week)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.leave.models import LeaveRules

_PELLI = load_ccnl("pelli-cuoio-industria-assopellettieri")


def _tiers(ccnl: CCNL) -> list[tuple[int, str]]:
    assert ccnl.work_rules is not None
    rules: LeaveRules | None = ccnl.work_rules.leave_rules
    assert rules is not None
    return [(t.service_months_min, str(t.annual_days)) for t in rules.entitlement_tiers]


def test_operai_keep_twenty_days() -> None:
    """The operai have four weeks at any seniority."""
    ccnl = with_sickness_variant(_PELLI, WorkerCategory.OPERAIO, Permanent())
    assert _tiers(ccnl) == [(0, "20")]


def test_impiegati_and_quadri_take_the_fifth_week_after_eight_years() -> None:
    """Impiegati and quadri reach 25 days after 96 months of service."""
    for category in (WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO):
        ccnl = with_sickness_variant(_PELLI, category, Permanent())
        assert _tiers(ccnl) == [(0, "20"), (96, "25")]


def test_no_category_keeps_the_general_rule() -> None:
    """Without a category the general leave rules apply."""
    assert _tiers(with_sickness_variant(_PELLI, None, Permanent())) == [(0, "20")]
