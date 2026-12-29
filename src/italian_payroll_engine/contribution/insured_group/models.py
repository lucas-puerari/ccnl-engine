"""INPS rates of a group of workers its sector table sets apart.

INPS gives the employers of one statistical code (CSC) one rate for each
group of workers.  The owners of buildings and the condominiums (CSC 7.06.01,
Tabella 7.20 of INPS circ. 194/2014) pay for the cleaners the rates of the
terziario; for the porters 32.30% of IVS in place of 33.00%, 8.84% of it the
worker's in place of 9.19%, and no sickness contribution; for the office staff
no sickness contribution.  The group of a worker follows the level:
``CCNLMeta.insured_groups`` names it, the rate file of the year holds what the
group does not pay of the rates of the sector.

A group without the sickness contribution has no INPS sickness indemnity: the
CCNL pays the sickness of its workers in its place (Proprietari di fabbricati
art. 108 c. 1: "in quanto sprovvisti della relativa copertura previdenziale
legale").

The rates of an apprentice are those of the law for every group (L. 296/2006
art. 1 c. 773), and are not changed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import NonNegativeRate

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.rate.models import InpsRates

__all__ = ["InsuredGroup", "with_insured_group"]


class InsuredGroup(BaseModel):
    """What a group of workers does not pay of the rates of its sector.

    Attributes:
        employee_ivs_cut: IVS of the worker above the one of the group.
        employer_ivs_cut: IVS of the employer above the one of the group.
        employer_sickness_cut: Sickness contribution the sector rate holds
            and the group does not owe; above zero, INPS pays its workers no
            sickness indemnity.
        provenance: The column of the INPS table.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employee_ivs_cut: NonNegativeRate
    employer_ivs_cut: NonNegativeRate
    employer_sickness_cut: NonNegativeRate
    provenance: RuleProvenance

    @property
    def sickness_insured(self) -> bool:
        """Whether INPS insures the group for the sickness indemnity."""
        return not self.employer_sickness_cut


def with_insured_group(rates: InpsRates, group: str | None) -> InpsRates:
    """Return ``rates`` for the workers of ``group``.

    Args:
        rates: Rates of the sector, resolved for the headcount.
        group: Group of the worker's level; ``None`` for the workers the
            rates of the sector are for.

    Returns:
        ``rates`` without a group; else a copy lowered by what the group does
        not pay, which names it in ``insured_group``.  ``relief_excluded``
        stays: it holds neither IVS nor sickness.

    Raises:
        DataIntegrityError: When the rates of the year have no such group.
    """
    if group is None:
        return rates
    found = rates.insured_groups.get(group)
    if found is None:
        msg = (
            f"meta.insured_groups names the group {group!r}, which the INPS "
            f"rates of the year do not hold ({sorted(rates.insured_groups)})"
        )
        raise DataIntegrityError(msg)
    employer = found.employer_ivs_cut + found.employer_sickness_cut
    return rates.model_copy(
        update={
            "employee_rate": rates.employee_rate - found.employee_ivs_cut,
            "employee_ivs_rate": rates.employee_ivs_rate - found.employee_ivs_cut,
            "employer_rate": rates.employer_rate - employer,
            "employer_ivs_rate": rates.employer_ivs_rate - found.employer_ivs_cut,
            "employer_rate_by_category": {
                category: rate - employer
                for category, rate in rates.employer_rate_by_category.items()
            },
            "insured_group": found,
        }
    )
