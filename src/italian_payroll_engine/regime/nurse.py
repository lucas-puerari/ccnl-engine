"""Statutory coverage and net basis of the nurses' overtime regime."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from italian_payroll_engine.pay_item.rounding.policies import contribution_base, money
from italian_payroll_engine.regime.models import PreferentialTaxRegime

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.regime.requirement.rules import RegimeFacts

NURSE_OVERTIME = "nurse_overtime"
type NurseOvertimeCoverage = Literal["ssn", "accredited_private"]

_COMMON = {
    "regime_id": NURSE_OVERTIME,
    "eligible_kinds": ["overtime_earning"],
    "valid_until_year": 9999,
    "flat_tax_rate": "0.05",
    "waivable": False,
    "source_status": "derived",
}
_SSN = PreferentialTaxRegime.model_validate({
    **_COMMON,
    "valid_from_year": 2025,
    "required_sector": "public",
    "source": {
        "source_document": {
            "document_id": "ade-circ-4e-2025",
            "title": "Agenzia delle Entrate, circolare 4/E del 16 maggio 2025",
            "kind": "amministrazione",
        },
        "page": "35",
        "section": "art. 1 comma 354",
        "quote": (
            "erogati agli infermieri dipendenti dalle aziende e dagli enti "
            "del Servizio sanitario nazionale"
        ),
    },
})
_PRIVATE = PreferentialTaxRegime.model_validate({
    **_COMMON,
    "valid_from_year": 2026,
    "required_sector": "private",
    "source": {
        "source_document": {
            "document_id": "l-199-2025",
            "title": "L. 199/2025, legge di bilancio 2026",
            "kind": "legge",
        },
        "page": "163",
        "section": "art. 1 commi 944-945",
        "quote": (
            "dipendenti delle strutture sanitarie e socio-sanitarie private accreditate"
        ),
    },
})


def nurse_regime(
    coverage: NurseOvertimeCoverage | None,
    request: PeriodCalculationRequest,
    facts: RegimeFacts,
) -> tuple[PreferentialTaxRegime | None, RegimeFacts]:
    """Select the statutory rule and resolve its one eligibility fact.

    Returns:
        The applicable regime, if configured, and the worker facts for assessment.
    """
    if coverage is None:
        return None, facts
    if coverage == "ssn":
        return _SSN, replace(
            facts,
            nurse_overtime="infermiere" in request.held_roles,
        )
    return _PRIVATE, replace(
        facts,
        nurse_overtime=request.private_nurse_overtime,
    )


def nurse_contribution_rate(
    overtime: Decimal, base: Decimal, contributions: Decimal, *, whole_euro: bool
) -> Decimal:
    """Allocate actual worker contributions proportionally, as for PdR.

    Returns:
        The effective contribution rate on the eligible overtime. Overtime
        alone takes the whole contribution, including rounding residuals.
    """
    denominator = (
        base
        if overtime == base
        else contribution_base(
            base,
            whole_euro=whole_euro,
        )
    )
    return min(Decimal(1), contributions / (denominator or overtime))


@dataclass(frozen=True, slots=True)
class NurseOvertimeBasis:
    """Applied worker contribution rate and gross already assessed in this run."""

    rate: Decimal | None = None
    before: Decimal = Decimal(0)

    def net(self, gross: Decimal) -> Decimal:
        """Allocate worker contributions to overtime.

        Returns:
            The cumulative net, leaving rounding residuals on ordinary pay.
        """
        return gross - money(gross * (self.rate or Decimal(0)))
