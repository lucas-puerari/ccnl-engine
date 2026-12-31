"""Calendar boundaries of a site allowance retained during sickness."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.pay.site_allowance.hospital.rules import (
    hospital_daily_allowance,
)
from italian_payroll_engine.sickness.pay.site_allowance.models import (
    HospitalDailyAllowance,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms


def test_site_allowance_skips_days_off_and_the_day_after_the_segment() -> None:
    """Only Thursday and Saturday pay half of €20 each; Friday and Sunday are off."""
    first, sunday = date(2026, 3, 5), date(2026, 3, 8)
    episode = SicknessEpisode("sample", first, date(2026, 3, 9))
    allowance = HospitalDailyAllowance(
        role="site",
        amount=Decimal(20),
        stay_day=1,
        ordinary_day=1,
        continuation_share=Decimal(".5"),
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    ccnl = SicknessRules(
        carenza_integration_rate=Decimal(0),
        full_pay_integration_rate=Decimal(1),
        hospital_daily_allowance=allowance,
    )
    terms = SicknessTerms(
        quota=DailyQuota(
            DailyDivisorMethod.BY_26, Decimal(26), days_off=frozenset({4}), rest_day=6
        ),
        rules=SickPayRules(load_sick_pay_rates(), True, ccnl),
        roles=frozenset({"site"}),
    )
    segment = SickDaySegment(
        first, sunday, 1, SickDayKind.INDEMNIFIED, Decimal(".5"), Decimal(1)
    )
    pay = EpisodePay((segment,), (Decimal(2),))
    assert hospital_daily_allowance(episode, pay, terms) == Decimal(20)
