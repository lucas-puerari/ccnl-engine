"""CUAF exemption of the employers that pay an equivalent family treatment.

The land reclamation consortia owe no CUAF contribution (0.68%) when they
guarantee their workers a treatment for family dependants not lower than
the assegno per il nucleo familiare (INPS circ. 104/2023, point 2.c).  The
employer rate of their sector holds the CUAF; whether the consortium meets
the condition is known to it only:
:attr:`~italian_payroll_engine.employer.inputs.EmployerProfile.cuaf_exemption` states
it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import NonNegativeRate

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.rate.models import InpsRates

__all__ = ["CuafExemption", "with_cuaf_exemption"]


class CuafExemption(BaseModel):
    """The CUAF share of the employer rate an equivalent treatment removes.

    Attributes:
        rate: CUAF rate the employer rate holds.
        provenance: Where the condition and the rate are read from.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: NonNegativeRate
    provenance: RuleProvenance | None = None


def with_cuaf_exemption(rates: InpsRates, exempt: bool | None) -> InpsRates:
    """Return ``rates`` for an employer that is or is not exempt from the CUAF.

    Args:
        rates: Rates resolved for the employer.
        exempt: Whether the employer pays an equivalent family treatment;
            ``None`` when unknown.

    Returns:
        ``rates`` unchanged when the sector has no such exemption or the
        employer is not exempt; with it, the employer and category rates
        lowered by the CUAF; with the fact unknown, ``rates`` charging the
        CUAF and flagged ``cuaf_exemption_open``, for a ``missing_fact``
        issue.
    """
    cuaf = rates.cuaf_exemption
    if cuaf is None or exempt is False:
        return rates
    if exempt is None:
        return rates.model_copy(update={"cuaf_exemption_open": True})
    return rates.model_copy(
        update={
            "employer_rate": rates.employer_rate - cuaf.rate,
            "employer_rate_by_category": {
                category: rate - cuaf.rate
                for category, rate in rates.employer_rate_by_category.items()
            },
        }
    )
