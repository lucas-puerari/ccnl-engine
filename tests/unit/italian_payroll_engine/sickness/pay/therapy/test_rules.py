"""Art. 43 uses the Art. 58 target only on the certified treatment dates."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.services import sickness_terms
from tests.unit.italian_payroll_engine.working_time.category.builders import context


def test_a_certified_therapy_day_splits_identically_treated_waiting_days() -> None:
    """Ordinary €61.91, protected €57.94, ordinary €61.91; same deduction."""
    first, certified, last = (date(2026, 3, n) for n in (10, 11, 12))
    illness = SicknessEpisode("s", first, last, excluded_comporto_days=(certified,))
    ctx = context(
        "sanita-privata-aiop-aris", "A1", illness, roles=frozenset({"radiation_risk"})
    )
    terms = sickness_terms(ctx)
    assert terms.therapy_monthly_pay == Decimal("1506.44")
    pay = episode_pay(illness, (first, last), terms)
    assert pay is not None
    assert [(s.first, s.last) for s in pay.segments] == [
        (d, d) for d in (first, certified, last)
    ]
    assert pay.carenza == Decimal("181.76")
    assert pay.absence == Decimal("185.74")
    assert pay.inps == 0
