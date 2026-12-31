"""2014 signed CCNL art. 55 section 13, PDF p. 58.

Apprentice qualified-category pay ends at day 180. On EUR 100 net daily
pay, a qualified manual worker would get EUR 34 in wood or EUR 45 in
stone on day 181; the apprentice gets no contractual top-up that day.
Wood preserves nine months in twelve; stone nine months in eighteen.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.subsector.rules import with_subsector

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
    assert rules.after_probation is False  # art. 55(13)(b) does not limit pay
    episode = SicknessEpisode("ill", _START, _START + timedelta(days=199))
    treatment = SickPayRules(load_sick_pay_rates(), True, rules).treatment(
        episode, SicknessHistory(())
    )
    assert treatment(180, _START + timedelta(days=179)).rate == Decimal(1)
    assert treatment(181, _START + timedelta(days=180)).rate == Decimal(0)


@pytest.mark.parametrize("sector", ["legno", "lapidei"])
def test_apprentice_in_probation_is_paid_for_sickness(sector: str) -> None:
    """Art. 55(4) preserves the job one month in prova.

    Art. 55(13), p. 58 says 'non in prova' only for job preservation,
    then 'Agli apprendisti trova applicazione il trattamento economico di
    malattia ... fino al 180° giorno' without restricting probation.
    An eight-day illness at EUR 100 net/day pays day eight EUR 100,
    not zero as the former after_probation flag did.
    """
    ccnl, _ = with_subsector(load_ccnl(_ID), sector, WorkerCategory.OPERAIO)
    selected = with_sickness_variant(
        ccnl, WorkerCategory.OPERAIO, Apprentice(months_elapsed=0)
    )
    rules = selected.work_rules.sickness_rules if selected.work_rules else None
    assert rules is not None
    episode = SicknessEpisode("probation", _START, _START + timedelta(days=7))
    pay = SickPayRules(
        load_sick_pay_rates(),
        True,
        rules,
        worker=SicknessWorker(apprentice=True, probation_until=date(2026, 2, 1)),
    ).treatment(episode, SicknessHistory(()))
    assert pay(8, _START + timedelta(days=7)).rate * Decimal(100) == Decimal(100)


def test_permanent_manual_worker_keeps_late_band() -> None:
    """The apprentice cap must not erase the qualified worker's late band."""
    ccnl, _ = with_subsector(load_ccnl(_ID), "lapidei", WorkerCategory.OPERAIO)
    chosen = with_sickness_variant(ccnl, WorkerCategory.OPERAIO, Permanent())
    assert chosen.work_rules is not None
    assert chosen.work_rules.sickness_rules is not None
    assert chosen.work_rules.sickness_rules.day_bands[1].integration_rate == Decimal(
        "0.45"
    )
