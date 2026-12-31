"""2014 art. 49 PDF p. 50; 2022 renewal art. 49 PDF p. 7.

Other certified grave infirmities keep the 2014 additional 12 months of
comporto (24 months total) in a 24-month window, without the 2022 premium.
The 2022 certified life-saving-therapy cohort has 12 months in 24, and
receives 50% net on days 181-270: EUR 50 on a EUR 100 net daily wage,
not the ordinary EUR 34 in wood or EUR 45 in stone. Ordinary serious illness
alone does not establish a certified therapy.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.subsector.rules import with_subsector

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.rules import CcnlDay

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_START = date(2026, 1, 1)
_THERAPY = SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
_OTHER = SeriousIllnessKind.CERTIFIED_LISTED_GRAVE_PATHOLOGY


def _treatment(
    sector: str,
    kind: SeriousIllnessKind | None,
    *,
    apprentice: bool = False,
    serious: bool | None = None,
) -> list[CcnlDay]:
    """Classify a long certified sickness under the selected sector.

    Returns:
        The days at the 181st, 366th and 731st illness day.
    """
    ccnl, _ = with_subsector(load_ccnl(_ID), sector, WorkerCategory.OPERAIO)
    contract = Apprentice(6) if apprentice else Permanent()
    selected = with_sickness_variant(ccnl, WorkerCategory.OPERAIO, contract)
    assert selected.work_rules is not None
    rules = selected.work_rules.sickness_rules
    assert rules is not None
    illness = SicknessEpisode(
        "ill",
        _START,
        _START + timedelta(days=739),
        serious_illness=kind is not None if serious is None else serious,
        serious_illness_kind=kind,
    )
    days = SickPayRules(load_sick_pay_rates(), True, rules).treatment(
        illness, SicknessHistory(())
    )
    return [days(n, _START + timedelta(days=n - 1)) for n in (181, 366, 731)]


@pytest.mark.parametrize(
    ("sector", "ordinary"), [("legno", "0.34"), ("lapidei", "0.45")]
)
def test_2022_therapy_late_pay_and_2014_other_grave_comporto(
    sector: str, ordinary: str
) -> None:
    """Only certified therapy raises late pay; other grave infirmity extends the job."""
    therapy = _treatment(sector, _THERAPY)
    other = _treatment(sector, _OTHER)
    plain = _treatment(sector, None)
    unclassified = _treatment(sector, None, serious=True)
    assert therapy[0].rate == Decimal("0.50")
    assert Decimal(100) * therapy[0].rate == Decimal(50)
    assert Decimal(100) * plain[0].rate == Decimal(100) * Decimal(ordinary)
    assert other[0].rate == plain[0].rate == unclassified[0].rate == Decimal(ordinary)
    assert therapy[1].beyond_comporto
    assert not other[1].beyond_comporto
    assert other[2].beyond_comporto
    assert plain[1].beyond_comporto
    assert unclassified[1].beyond_comporto


@pytest.mark.parametrize("sector", ["legno", "lapidei"])
def test_2022_certified_therapy_includes_apprentices(sector: str) -> None:
    """The later 50% therapy clause also protects an apprentice after day 180."""
    therapy = _treatment(sector, _THERAPY, apprentice=True)
    other = _treatment(sector, _OTHER, apprentice=True)
    assert therapy[0].rate == Decimal("0.50")
    assert other[0].rate == Decimal(0)
    assert therapy[1].beyond_comporto
    assert not other[1].beyond_comporto
    assert other[2].beyond_comporto
