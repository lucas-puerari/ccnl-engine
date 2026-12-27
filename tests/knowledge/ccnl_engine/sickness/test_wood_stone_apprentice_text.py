"""2014 signed CCNL art. 55 section 13, PDF p. 58.

Apprentice qualified-category pay ends at day 180. On EUR 100 net daily
pay, a qualified manual worker would get EUR 34 in wood or EUR 45 in
stone on day 181; the apprentice gets no contractual top-up that day.
Wood preserves nine months in twelve; stone nine months in eighteen.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.apprentice.inputs import Apprentice
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.inputs import Permanent
from ccnl_engine.sickness.day.models import SickPayRules
from ccnl_engine.sickness.history import SicknessHistory
from ccnl_engine.sickness.indemnity.loaders import load_sick_pay_rates
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.sickness.variant.rules import with_sickness_variant
from ccnl_engine.working_time.subsector.rules import with_subsector

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_START = date(2026, 1, 1)


@pytest.mark.parametrize(("sector", "window"), [("legno", 12), ("lapidei", 18)])
@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
def test_apprentice_pay_ends_at_180_and_job_lasts_nine_months(
    sector: str, window: int, category: WorkerCategory
) -> None:
    """The job limit differs by sector, but both apprentice rates end at 180."""
    ccnl, _ = with_subsector(load_ccnl(_ID), sector, category)
    selected = with_sickness_variant(ccnl, category, Apprentice(months_elapsed=6))
    rules = selected.work_rules.sickness_rules if selected.work_rules else None
    assert rules is not None
    (comporto,) = rules.comporto_windows
    assert (comporto.window_months, comporto.comporto_days) == (window, 270)
    assert rules.max_duration_days == 270
    assert rules.after_probation == "apprentices"
    episode = SicknessEpisode("ill", _START, _START + timedelta(days=199))
    treatment = SickPayRules(load_sick_pay_rates(), True, rules).treatment(
        episode, SicknessHistory(())
    )
    assert treatment(180, _START + timedelta(days=179)).rate == Decimal(1)
    assert treatment(181, _START + timedelta(days=180)).rate == Decimal(0)


def test_permanent_manual_worker_keeps_late_band() -> None:
    """The apprentice cap must not erase the qualified worker's late band."""
    ccnl, _ = with_subsector(load_ccnl(_ID), "lapidei", WorkerCategory.OPERAIO)
    chosen = with_sickness_variant(ccnl, WorkerCategory.OPERAIO, Permanent())
    assert chosen.work_rules is not None
    assert chosen.work_rules.sickness_rules is not None
    assert chosen.work_rules.sickness_rules.day_bands[1].integration_rate == Decimal(
        "0.45"
    )
