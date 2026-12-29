"""Clause that starts the contractual contribution of a new hire later."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class ContributionDeferral(BaseModel):
    """Contribution of a new hire owed only past the first months.

    Prevedi, accord of 4 July 2025 and addendum of 15 July 2025
    (:mod:`~italian_payroll_engine.fund.contractual.deferral.rules`).

    Attributes:
        hired_from: First day of hire of the workers it covers.
        months: Months the employment must exceed; the next one pays them too.
        month_minimum_days: Days of employment that make a month count.
        end_sum_monthly: Gross sum per month of an employment that does not
            exceed them, by level (table A, impiegati).
        end_sum_hourly: The same per ordinary hour worked (table B, operai),
            paid net of its withholdings to the Cassa Edile.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hired_from: date
    months: int = Field(ge=1)
    month_minimum_days: int = Field(ge=1, le=28)
    end_sum_monthly: dict[str, Decimal] = Field(default_factory=dict)
    end_sum_hourly: dict[str, Decimal] = Field(default_factory=dict)
    provenance: RuleProvenance
