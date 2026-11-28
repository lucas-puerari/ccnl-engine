"""The CCNL terms a run pays a trasferta with."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.errors import MissingRuleError

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.working_time.travel.models import CcnlTravelAllowance

__all__ = ["TravelTerms"]

_ZERO = Decimal(0)


@dataclass(frozen=True)
class TravelTerms:
    """The CCNL travel allowance a run pays a trasferta with.

    Attributes:
        rules: CCNL amounts and TFR rule, ``None`` when the CCNL has none.
        ruleset: Ruleset identifier of the CCNL.
        monthly_minimum: Monthly minimum of the level, for a share of it.
        monthly_pay: Monthly retribuzione di fatto, for a share of it.
        monthly_normal: Monthly minimum and seniority increments, the
            normale retribuzione of a share of it.
        category: Category of the worker, for an allowance of some
            categories only; ``None`` when unknown.
        subsector: Sub-sector of the employer, for an allowance of some
            sub-sectors only; ``None`` when not stated.
    """

    rules: CcnlTravelAllowance | None
    ruleset: str
    monthly_minimum: Decimal = _ZERO
    monthly_pay: Decimal = _ZERO
    monthly_normal: Decimal = _ZERO
    category: WorkerCategory | None = None
    subsector: str | None = None

    def monthly(self, base: str) -> Decimal:
        """Return the monthly pay a share of the daily pay is taken of.

        Returns:
            The minimum, the normale retribuzione or the retribuzione di fatto.
        """
        if base == "minimum":
            return self.monthly_minimum
        return self.monthly_normal if base == "normal" else self.monthly_pay

    def entitled(self, rules: CcnlTravelAllowance, day: date) -> bool:
        """Return whether the worker has the CCNL allowance.

        Returns:
            ``True`` when the employer's sub-sector and the worker's
            category are among those the allowance names (any, when it
            names none).

        Raises:
            MissingRuleError: When the allowance is of some sub-sectors or
                categories and the employer's or the worker's is unknown.
        """
        if rules.subsectors:
            if self.subsector is None:
                msg = (
                    "the CCNL pays the trasferta to the employers of some "
                    "sub-sectors only: state EmployerProfile.subsector"
                )
                raise MissingRuleError(msg, as_of=day, feature="travel_allowance")
            if self.subsector not in rules.subsectors:
                return False
        if not rules.categories:
            return True
        if self.category is None:
            msg = "the CCNL pays the trasferta to some categories only: state it"
            raise MissingRuleError(msg, as_of=day, feature="travel_allowance")
        return self.category in rules.categories
