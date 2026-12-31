"""Annual construction loyalty premium and one-time milestone parameters."""

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class LoyaltyPremium(BaseModel):
    """Annual anniversary award for clerical employees and middle managers.

    Milestone awards may instead be once-only and cover manual workers.

    The monthly run-chain pay approximates the CCNL's enumerated elements;
    interruptions of actual service and group-company continuity are not
    represented by the employment start date alone. A once-only milestone
    can additionally restrict the eligible categories and employer subsectors;
    manual workers may use a specified number of normal hourly wages.
    An annual clause can explicitly authorize whole-month twelfths on a
    non-disciplinary dismissal after the preceding anniversary award.
    Other agreements may specify monthly pay for manual workers and restrict
    eligibility to employees already in service on a historical date.
    A recognised-service milestone uses the caller's seniority fact, which
    must describe the service credited for that award, not merely increments;
    a ``career`` milestone reads its career months when stated (BCC art. 102,
    service in the movement). ``base_allowances`` lists the only allowance
    codes an award on enumerated items takes besides the minimo and the
    seniority (:mod:`~italian_payroll_engine.compensation.loyalty.base.rules`).
    A clause may value the hours by its own divisor (``hourly_divisor``) and
    settle, when the employment ends before the threshold by death or
    permanent incapacity, ``early_hours`` of normal pay of the category for
    each whole year of service (Alimentari saccarifero, punto 25), or
    ``early_exit_months``: the months of the award due, by the year of
    service begun, when it ends before the threshold not by a just cause
    (Consorzi agrari art. 43 c. 2: two from the 21st year, three from the
    25th).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    service_years: int = Field(gt=0)
    months: Decimal = Field(default=Decimal(1), gt=0)
    recurrence: Literal["annual", "once"] = "annual"
    dismissal_pro_rata: bool = False
    categories: tuple[WorkerCategory, ...] = (
        WorkerCategory.IMPIEGATO,
        WorkerCategory.QUADRO,
    )
    subsectors: tuple[str, ...] = ()
    levels: tuple[str, ...] = ()
    service_basis: Literal["actual", "recognised", "career"] = "actual"
    base_allowances: tuple[str, ...] | None = None
    manual_hours: Decimal | None = Field(default=None, gt=0)
    manual_monthly_pay: bool = False
    in_service_on: date | None = None
    hourly_divisor: Decimal | None = Field(default=None, gt=0)
    early_hours: dict[WorkerCategory, Decimal] = Field(default_factory=dict)
    early_exit_months: dict[int, Decimal] = Field(default_factory=dict)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _manual_rate_required(self) -> "LoyaltyPremium":
        """Require an hourly award when manual workers are eligible.

        Returns:
            The validated award parameters.

        Raises:
            ValueError: If a manual worker would otherwise receive monthly pay.
        """
        if self.manual_monthly_pay and self.manual_hours is not None:
            msg = "manual_monthly_pay cannot be combined with manual_hours"
            raise ValueError(msg)
        if (
            WorkerCategory.OPERAIO in self.categories
            and self.manual_hours is None
            and not self.manual_monthly_pay
        ):
            msg = (
                "manual_hours is required for manual workers "
                "unless manual_monthly_pay is true"
            )
            raise ValueError(msg)
        return self
