"""Energia art. 47: the pay counted over a window shorter than the comporto's.

"Periodo di comporto non continuativo: 9 mesi in un anno" (art. 46) and
"5,5 mensilità nell'arco di 9 mesi consecutivi" (art. 47): 4 months at
100% and 3 at 50% counted over 9 months, the comporto over 12.

An earlier illness of 153 days (2025-06-01 to 2025-10-31), a new one from
2026-06-01.  The pay window of 9 months that ends on 2026-06-01 starts on
2025-09-02 and holds 60 of the earlier days; the comporto window of 12
months starts on 2025-06-02 and holds 152.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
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
_DAY = date(2026, 6, 1)
_EARLIER = SicknessEpisode("a", date(2025, 6, 1), date(2025, 10, 31))


def _treatment(pay_window_months: int | None) -> CumulativeTreatment:
    band = SicknessSeniorityBand(
        seniority_months_from=0,
        full_pay_days=122,
        comporto_days=274,
        window_months=12,
        pay_window_months=pay_window_months,
        steps=(
            SicknessDayBand(
                day_from=123, day_until=214, integration_rate=Decimal("0.50")
            ),
        ),
    )
    cumulation = SicknessCumulation(
        window_years=1, reduced_integration_rate=Decimal(0), bands=(band,)
    )
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        net_basis=False,
        cumulation=cumulation,
    )
    worker = SicknessWorker(
        seniority=SeniorityFact(12, date(2026, 1, 1), SenioritySource.PAYSLIP)
    )
    episode = SicknessEpisode("e", _DAY, _DAY + timedelta(days=99))
    return CumulativeTreatment(rules, cumulation, episode, (_EARLIER,), worker)


def test_the_pay_counts_over_9_months_the_comporto_over_12() -> None:
    """60 earlier days in the pay window, 152 in the comporto window."""
    treatment = _treatment(9)
    assert treatment.chain_days(_DAY) == 60 + 1
    assert treatment.comporto_count(_DAY) == 152 + 1


def test_without_a_pay_window_the_pay_counts_over_the_comporto_window() -> None:
    """No pay window: the full-pay days count over the 12 months."""
    assert _treatment(None).chain_days(_DAY) == 152 + 1


def test_the_full_pay_ends_on_the_pay_window_count() -> None:
    """Over 9 months the 100 days stay below 122: all in full.

    Over 12 months the 152 earlier days are past the 122: the first day is
    already reduced.
    """
    treatment = _treatment(9)
    assert treatment.first_reduced() == _DAY + timedelta(days=100)
    assert _treatment(None).first_reduced() == _DAY
