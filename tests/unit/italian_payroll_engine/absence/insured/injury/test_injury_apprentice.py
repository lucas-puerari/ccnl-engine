"""The injury integration of apprentices (Confesercenti art. 189, Sport art. 105).

"Per gli apprendisti le misure previste dai punti 2) e 3) del precedente
comma sono fissate rispettivamente nell'80% e nel 90%": the bands of
points 2) and 3) drop from 90% and 100% to 80% and 90%; the waiting days
of point 1) stay at 60%. The pay has one extra month: the INAIL
day is 100 x 13 / 12 for both.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.models import InjuryIntegrationBand
from italian_payroll_engine.absence.insured.injury.services import injury_pay
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.models import InjuryRules
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.holiday.rules import covered_target_holidays
from italian_payroll_engine.sickness.term.rules import DailyQuota

_PAY = MonthPay(
    chain=MonthlyPayChain(base=Decimal(3000), seniority=Decimal(0), allowances=()),
    quota=DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
    extra_months=1,
    employee_rate=Decimal("0.0919"),
)


def _rules(name: str) -> InjuryRules:
    work = load_ccnl(name).work_rules
    assert work is not None
    assert work.insured_absence is not None
    rules = work.insured_absence.injury
    assert rules is not None
    return rules


@pytest.mark.parametrize("name", ["terziario-confesercenti", "impianti-sportivi-sport"])
def test_apprentice_month_uses_the_80_and_90_bands(name: str) -> None:
    """January injury: waiting days 2-4 pay 3 x 60 = 180.

    The target is 16 x 80 + 10 x 90 = 2180 (January 31 is outside BY_30).
    INAIL pays 27 x 65 = 1755; the net offset is 1755 / .9081 = 1932.61.
    The January 6 holiday adds 100 - (65 + 80 - 65 / .9081) = 26.58,
    leaving 2180 - 1932.61 + 26.58 = 273.97 in both cases.
    """
    clause = _rules(name)
    apprentice = clause.for_worker(apprentice=True)
    assert [(b.day_from, b.rate) for b in apprentice.integration_bands[:2]] == [
        (4, Decimal("0.80")),
        (20, Decimal("0.90")),
    ]
    assert clause.for_worker(apprentice=False) is clause
    paid = injury_pay(
        date(2026, 1, 1),
        date(2026, 1, 31),
        date(2026, 1, 1),
        _PAY,
        Decimal(200),
        Decimal(40),
        load_insured_absence_rates().injury,
        apprentice,
        covered_target_holidays(clause.holiday, load_national_holidays(), 2026),
    )
    assert (paid.carenza, paid.indemnity, paid.integration) == (
        Decimal("180.00"),
        Decimal("1755.00"),
        Decimal("273.97"),
    )


def test_rules_without_apprentice_bands_keep_the_general_bands() -> None:
    """An apprentice of a clause without apprentice bands has the general ones."""
    clause = _rules("ced-assoced")
    assert clause.apprentice_bands == ()
    assert clause.for_worker(apprentice=True) is clause


def test_apprentice_bands_need_general_bands_in_day_order() -> None:
    """Apprentice bands replace general bands, and keep their day order."""
    provenance = _rules("terziario-confesercenti").provenance
    band = InjuryIntegrationBand(day_from=4, rate=Decimal("0.8"))
    late = InjuryIntegrationBand(day_from=20, rate=Decimal("0.9"))
    with pytest.raises(ValueError, match="replace integration bands"):
        InjuryRules(apprentice_bands=(band,), provenance=provenance)
    with pytest.raises(ValueError, match="must be in order"):
        InjuryRules(
            integration_bands=(band,),
            apprentice_bands=(late, band),
            provenance=provenance,
        )
