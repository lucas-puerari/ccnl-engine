"""AIA art. 26: one illness ends at 365 days, an oncological one at 548.

"sei mesi di retribuzione intera e sei mesi di mezza retribuzione"; for the
"patologie oncologiche e/o cronico degenerative" "i primi sei mesi di
conservazione del posto saranno retribuiti al cinquanta per cento".  Day 400
of one illness: past the comporto of an ordinary illness, within the 548
days of an oncological one, at 50%.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessDayBand,
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_ONE = Decimal(1)
_START = date(2025, 1, 1)


def _treatment(
    kind: SeriousIllnessKind | None, *, serious_days: int | None = 548
) -> CumulativeTreatment:
    band = SicknessSeniorityBand(
        seniority_months_from=0,
        full_pay_days=183,
        comporto_days=365,
        single_comporto_days=365,
        serious_comporto_days=serious_days,
        steps=(
            SicknessDayBand(
                day_from=184, day_until=549, integration_rate=Decimal("0.50")
            ),
        ),
    )
    cumulation = SicknessCumulation(
        window_years=1,
        reduced_integration_rate=Decimal(0),
        bands=(band,),
        qualifying_kinds=frozenset({SeriousIllnessKind.ONCOLOGICAL}),
    )
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        net_basis=False,
        cumulation=cumulation,
    )
    episode = SicknessEpisode(
        "e",
        _START,
        _START + timedelta(days=599),
        serious_illness=kind is not None,
        serious_illness_kind=kind,
    )
    worker = SicknessWorker(
        seniority=SeniorityFact(12, _START, SenioritySource.PAYSLIP)
    )
    return CumulativeTreatment(rules, cumulation, episode, (), worker)


def test_an_ordinary_illness_ends_at_365_days() -> None:
    """Day 400 is past the comporto of one ordinary illness."""
    day = _START + timedelta(days=399)
    assert _treatment(None).day(400, day).beyond_comporto


def test_an_oncological_illness_reaches_548_days_at_half_pay() -> None:
    """Day 400 of an oncological illness is paid at 50%; day 549 is past it."""
    treatment = _treatment(SeriousIllnessKind.ONCOLOGICAL)
    inside = treatment.day(400, _START + timedelta(days=399))
    assert not inside.beyond_comporto
    assert inside.rate == Decimal("0.50")
    assert treatment.day(549, _START + timedelta(days=548)).beyond_comporto


def test_another_kind_keeps_the_ordinary_comporto() -> None:
    """A condition the CCNL does not list ends at 365 days."""
    day = _START + timedelta(days=399)
    assert _treatment(SeriousIllnessKind.AIDS).day(400, day).beyond_comporto


def test_without_a_serious_comporto_the_single_one_holds() -> None:
    """No serious_comporto_days: an oncological illness ends at 365 too."""
    treatment = _treatment(SeriousIllnessKind.ONCOLOGICAL, serious_days=None)
    assert treatment.day(400, _START + timedelta(days=399)).beyond_comporto
