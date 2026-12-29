"""The work injury of a sub-sector in place of the CCNL's."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.absence.insured.injury_models import InjuryRules
from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.subsector.models import SubsectorRules
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_CCNL = load_ccnl("industria-turistica-federturismo")
_WORK = _CCNL.work_rules
assert _WORK is not None
assert _WORK.insured_absence is not None
assert _WORK.insured_absence.injury is not None
_SOURCE = _WORK.insured_absence.injury.provenance
_INJURY = InjuryRules(integration_rate=Decimal("0.75"), provenance=_SOURCE)


def _injury(
    insured: InsuredAbsenceRules | None, own: InjuryRules | None
) -> InsuredAbsenceRules | None:
    work = CCNLWorkRules(
        insured_absence=insured,
        subsector_rules={"spas": SubsectorRules(injury_rules=own)},
    )
    ccnl = _CCNL.model_copy(update={"work_rules": work})
    changed, _ = with_subsector(ccnl, "spas", None)
    assert changed.work_rules is not None
    return changed.work_rules.insured_absence


def test_the_injury_of_the_sub_sector_replaces_the_general_one() -> None:
    """The other insured absences stay."""
    general = InsuredAbsenceRules(
        injury=InjuryRules(integration_rate=Decimal(1), provenance=_SOURCE),
        seasonal_advanced=True,
    )
    assert _injury(general, _INJURY) == general.model_copy(update={"injury": _INJURY})


def test_a_sub_sector_without_an_injury_keeps_the_general_one() -> None:
    """Nothing changes, and nothing is added."""
    general = InsuredAbsenceRules(injury=_INJURY)
    assert _injury(general, None) == general
    assert _injury(None, None) is None
