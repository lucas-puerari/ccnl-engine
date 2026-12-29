"""A vertical weekly pattern need not specify seasonal months."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment


def test_vertical_week_without_season_scales_by_hours_only() -> None:
    """Two of five weekdays at eight hours give a 40% year share."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    pattern = WorkPattern(
        weekday_hours=(
            Decimal(8),
            Decimal(8),
            Decimal(0),
            Decimal(0),
            Decimal(0),
            Decimal(0),
            Decimal(0),
        )
    )
    worker = SicknessWorker(
        work_pattern=pattern, week_days=5, hours_share=Decimal("0.4")
    )
    episode = SicknessEpisode("week", date(2026, 1, 1), date(2026, 1, 1))
    treatment = YearTreatment(
        work.sickness_rules, episode, (), worker, lambda _: Decimal(1)
    )
    assert treatment.vertical_ratio == Decimal("0.4")
