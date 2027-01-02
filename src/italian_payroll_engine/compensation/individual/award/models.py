"""An employer-awarded individual element with a contractual ceiling."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.individual.inputs import IndividualElement


class IndividualAward(BaseModel):
    """Award terms that govern a declared monthly individual amount."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    from_day: date
    monthly_ceiling: Decimal = Field(gt=0)
    eligible_roles: frozenset[str] = Field(min_length=1)
    extra_months: bool
    tfr_relevant: bool
    provenance: RuleProvenance

    def apply(
        self, element: IndividualElement, roles: frozenset[str], day: date
    ) -> IndividualElement:
        """Verify the award and give it its contractual payroll treatment.

        Returns:
            The award at the declared amount, with contractual deferred-pay flags.

        Raises:
            InvalidInputError: When the date, role or amount invalidates the award.
        """
        path = f"Employment.individual_elements.{element.code}"
        if day < self.from_day or self.eligible_roles.isdisjoint(roles):
            msg = f"{element.code} requires a qualifying appointment in force"
            raise InvalidInputError(msg, field=path, feature="base_salary")
        if element.monthly > self.monthly_ceiling:
            msg = (
                f"{element.code} exceeds its monthly ceiling of {self.monthly_ceiling}"
            )
            raise InvalidInputError(msg, field=path, feature="base_salary")
        return replace(
            element,
            absorbable=False,
            extra_months=self.extra_months,
            tfr_relevant=self.tfr_relevant,
        )
