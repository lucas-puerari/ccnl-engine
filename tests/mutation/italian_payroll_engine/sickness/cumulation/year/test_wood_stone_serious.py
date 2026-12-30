"""2014 other grave infirmity and 2022 certified-therapy cohorts stay distinct."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.subsector.rules import with_subsector

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_START = date(2026, 1, 1)


@pytest.mark.parametrize(
    ("sector", "ordinary"), [("legno", "0.34"), ("lapidei", "0.45")]
)
def test_therapy_certification_not_interchangeable_with_grave_infirmity(
    sector: str, ordinary: str
) -> None:
    """EUR 100 net daily wage: 50 only for therapy, else 34 or 45."""
    ccnl, _ = with_subsector(
        load_ccnl("legno-lapidei-artigianato-confartigianato"),
        sector,
        WorkerCategory.OPERAIO,
    )
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.sickness_rules_by_category[WorkerCategory.OPERAIO]
    for kind, rate, limit in (
        (SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY, "0.5", True),
        (SeriousIllnessKind.CERTIFIED_LISTED_GRAVE_PATHOLOGY, ordinary, False),
    ):
        episode = SicknessEpisode(
            "long",
            _START,
            _START + timedelta(days=739),
            serious_illness=True,
            serious_illness_kind=kind,
        )
        day = SickPayRules(load_sick_pay_rates(), True, rules).treatment(
            episode, SicknessHistory(())
        )
        assert day(181, _START + timedelta(days=180)).rate == Decimal(rate)
        assert day(366, _START + timedelta(days=365)).beyond_comporto is limit


def test_therapy_changes_apprentice_limit_without_changing_other_infirmity() -> None:
    """An apprentice's 270-day ordinary limit becomes 365 or 630 by cohort."""
    ccnl, _ = with_subsector(
        load_ccnl("legno-lapidei-artigianato-confartigianato"),
        "legno",
        WorkerCategory.OPERAIO,
    )
    chosen = with_sickness_variant(ccnl, WorkerCategory.OPERAIO, Apprentice(6))
    assert chosen.work_rules is not None
    rules = chosen.work_rules.sickness_rules
    assert rules is not None
    for kind, at_366 in (
        (SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY, True),
        (SeriousIllnessKind.CERTIFIED_LISTED_GRAVE_PATHOLOGY, False),
    ):
        illness = SicknessEpisode(
            "long",
            _START,
            _START + timedelta(days=739),
            serious_illness=True,
            serious_illness_kind=kind,
        )
        day = SickPayRules(load_sick_pay_rates(), True, rules).treatment(
            illness, SicknessHistory(())
        )
        assert day(366, _START + timedelta(days=365)).beyond_comporto is at_366
