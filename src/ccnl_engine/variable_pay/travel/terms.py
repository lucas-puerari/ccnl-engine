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
        roles: Role codes of the worker (``Employment.roles``), for an
            allowance of some roles only; ``None`` when unknown.
    """

    rules: CcnlTravelAllowance | None
    ruleset: str
    monthly_minimum: Decimal = _ZERO
    monthly_pay: Decimal = _ZERO
    monthly_normal: Decimal = _ZERO
    category: WorkerCategory | None = None
    roles: frozenset[str] | None = None

    def monthly(self, base: str) -> Decimal:
        """Return the monthly pay a share of the daily pay is taken of.

        Returns:
            The minimum, the normale retribuzione or the retribuzione di fatto.
        """
        if base == "minimum":
            return self.monthly_minimum
        return self.monthly_normal if base == "normal" else self.monthly_pay

    def entitled(self, rules: CcnlTravelAllowance, day: date) -> bool:
        """Return whether the worker has the CCNL allowance by category and role.

        Returns:
            ``True`` without categories and roles, else whether the
            worker's category is one and the worker holds one of the roles.

        Raises:
            MissingRuleError: When the allowance is of some categories or
                roles and the worker's are unknown.
        """
        if rules.categories and self.category is None:
            msg = "the CCNL pays the trasferta to some categories only: state it"
            raise MissingRuleError(msg, as_of=day, feature="travel_allowance")
        if rules.roles and self.roles is None:
            msg = "the CCNL pays the trasferta to some roles only: state them"
            raise MissingRuleError(msg, as_of=day, feature="travel_allowance")
        by_category = not rules.categories or self.category in rules.categories
        held = self.roles or frozenset()
        by_role = not rules.roles or any(role in held for role in rules.roles)
        return by_category and by_role
