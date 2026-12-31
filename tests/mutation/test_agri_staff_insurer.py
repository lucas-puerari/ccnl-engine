"""Branches of agreement-specific insurer data and elective former festivals."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.models import InjuryRules
from italian_payroll_engine.absence.insured.insurer.models import (
    InsurerBand,
    check_bands,
)
from italian_payroll_engine.absence.insured.insurer.services import (
    injury_rates,
    insured_last,
)
from italian_payroll_engine.absence.insured.models import (
    InjuryBand,
    InjuryRates,
    InsuredAbsenceRules,
)
from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
from italian_payroll_engine.contribution.inail.services import insured_elsewhere
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


def test_insurer_bands_validation() -> None:
    """An empty list needs no waiting days; a nonempty one starts after them."""
    check_bands((), None)
    bands = (InsurerBand(day_from=3, rate=Decimal("0.8")),)
    check_bands(bands, 2)
    for invalid, waiting in (
        (bands, None),
        (bands, 1),
        ((*bands, InsurerBand(day_from=3, rate=Decimal(1))), 2),
        ((*bands, InsurerBand(day_from=2, rate=Decimal(1))), 2),
    ):
        with pytest.raises(ValueError, match="insurer bands"):
            check_bands(invalid, waiting)


def test_other_insurer_does_not_change_default_rates() -> None:
    """Only a CCNL with insurer bands replaces the INAIL rates."""
    provenance = RuleProvenance(status=ProvenanceStatus.ASSUMED)
    base = InjuryRates.model_construct(
        injury_day_rate=Decimal(1),
        carenza_days=3,
        carenza_rate=Decimal("0.6"),
        bands=(InjuryBand(day_from=4, rate=Decimal("0.6")),),
        weekly_days=6,
        provenance=provenance,
    )
    empty = InjuryRules.model_construct(insurer_bands=(), provenance=provenance)
    assert injury_rates(base, None) is base
    assert injury_rates(base, empty) is base
    enpaia = InjuryRules.model_construct(
        insurer_waiting_days=2,
        insurer_bands=(InsurerBand(day_from=3, rate=Decimal("0.8")),),
        provenance=provenance,
    )
    changed = injury_rates(base, enpaia)
    assert (changed.carenza_days, changed.carenza_rate) == (2, Decimal(1))
    assert changed.rate_on(3) == Decimal("0.8")
    assert base.rate_on(4) == Decimal("0.6")


def test_inail_premium_is_only_excluded_for_other_insurers() -> None:
    """Neither a missing agreement nor ordinary INAIL turns off its premium."""
    assert not insured_elsewhere(None)
    assert not insured_elsewhere(CCNLWorkRules.model_construct())
    empty = InsuredAbsenceRules.model_construct(
        injury=InjuryRules.model_construct(
            insurer_bands=(), provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED)
        )
    )
    assert not insured_elsewhere(CCNLWorkRules.model_construct(insured_absence=empty))
    special = empty.model_copy(
        update={
            "injury": InjuryRules.model_construct(
                insurer_bands=(InsurerBand(day_from=3, rate=Decimal("0.8")),),
                provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
            )
        }
    )
    assert insured_elsewhere(CCNLWorkRules.model_construct(insured_absence=special))


def test_insurer_comporto_boundaries() -> None:
    """The special insurer ends after 24 calendar months, never later."""
    on = date(2024, 1, 1)
    early, late = date(2025, 6, 1), date(2026, 1, 2)
    provenance = RuleProvenance(status=ProvenanceStatus.ASSUMED)
    rules = InjuryRules.model_construct(insurer_until_months=24, provenance=provenance)
    assert insured_last(on, late, None) == late
    assert (
        insured_last(on, late, InjuryRules.model_construct(provenance=provenance))
        == late
    )
    assert insured_last(on, early, rules) == early
    assert insured_last(on, late, rules) == date(2025, 12, 31)
