"""Directly reject a missing fixed-term sickness duration."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode


def test_fixed_term_needs_months_to_price_a_sick_day() -> None:
    """The unstated length is rejected before the share can be calculated."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.fixed_term_comporto_share is not None
    first = date(2026, 1, 1)
    year = YearTreatment(
        rules,
        SicknessEpisode("sick", first, first),
        (),
        SicknessWorker(fixed_term=True),
        lambda _: Decimal(1),
    )
    with pytest.raises(MissingRequiredFactError, match=r"FixedTerm\.planned_months"):
        year.day(1, first)
