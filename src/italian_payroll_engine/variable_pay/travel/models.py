"""The CCNL terms a run pays a trasferta with."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.variable_pay.travel.agreed.rules import at_level
from italian_payroll_engine.working_time.travel.night.rules import night_amount

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
    from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

__all__ = ["TravelTerms"]

_ZERO = Decimal(0)
#: The categories of a worker a CCNL of non-executives covers.
_STAFF = frozenset({
    WorkerCategory.OPERAIO,
    WorkerCategory.IMPIEGATO,
    WorkerCategory.QUADRO,
})
_TRANSFER: dict[str, object] = {"relocation_months": None, "provenance": None}


def _same_trasferta(rules: CcnlTravelAllowance) -> CcnlTravelAllowance | None:
    """Return the allowance every category has, when only the transfers differ.

    Legno arredamento 2026 (PDF p. 51): "30% della normale retribuzione
    giornaliera" for all, the transfers of operai and impiegati apart.

    Returns:
        The one of a category; ``None`` when the trasferta of two categories
        differs or a category has no entry of its own.
    """
    apart = tuple(rules.by_category.values())
    trips = [clause.model_copy(update=_TRANSFER) for clause in apart]
    if not rules.by_category.keys() >= _STAFF or any(t != trips[0] for t in trips):
        return None
    return apart[0]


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
        legacy: Whether the employer belongs to the legacy section, for a
            CCNL with an allowance of its own; ``None`` when unknown.
        pay_parts: Elements of ``monthly_pay`` by code, for a share that
            leaves some out.
        subsector: Sub-sector of the employer, for an allowance of some
            sub-sectors only; ``None`` when not stated.
        hourly: The hourly base of the worker, for the hours of travel.
        events: The trasferta events of the run, in order, for a CCNL that
            pays a number of days a month.
        superminimi: Monthly individual elements paid in the extra months.
        level_code: Level code selecting a diaria distinct from its category.
        rota: Contractual rota selecting the mission duration threshold.
        full_time_pay_parts: Unprorated pay elements for bands that retain
            the full-time rate; ``None`` if only the actual pay is available.
    """

    rules: CcnlTravelAllowance | None
    ruleset: str
    monthly_minimum: Decimal = _ZERO
    monthly_pay: Decimal = _ZERO
    monthly_normal: Decimal = _ZERO
    category: WorkerCategory | None = None
    roles: frozenset[str] | None = None
    legacy: bool | None = None
    pay_parts: tuple[tuple[str, Decimal], ...] = ()
    subsector: str | None = None
    hourly: HourlyTerms | None = None
    events: tuple[TravelAllowanceEvent, ...] = ()
    superminimi: Decimal = _ZERO
    level_code: str | None = None
    rota: str | None = None
    full_time_pay_parts: tuple[tuple[str, Decimal], ...] | None = None

    def monthly(
        self,
        base: str,
        excluded: tuple[str, ...] = (),
        included: tuple[str, ...] = (),
    ) -> Decimal:
        """Return the monthly pay a share of the daily pay is taken of.

        Returns:
            The minimum with the ``included`` elements, the normale
            retribuzione or the retribuzione di fatto, less the ``excluded``
            elements of the latter.
        """
        if base == "minimum":
            added = (v for code, v in self.pay_parts if code in included)
            return self.monthly_minimum + sum(added)
        if base == "normal":
            return self.monthly_normal
        left_out = (v for code, v in self.pay_parts if code in excluded)
        return self.monthly_pay - sum(left_out)

    def band_monthly(self, rules: CcnlTravelAllowance) -> Decimal:
        """Select the monthly base before any freeze of the travel bands.

        Returns:
            Full-time pay when the CCNL retains it and it is available;
            otherwise actual monthly pay, in either case less excluded codes.
        """
        parts = self.full_time_pay_parts
        if rules.bands_full_time is not None and parts is not None:
            return sum(
                (v for code, v in parts if code not in rules.bands_excluded), _ZERO
            )
        return self.monthly("pay", rules.bands_excluded)

    def share_base(self, share: TravelDailyShare, day: date) -> Decimal:
        """Return the pay ``share`` is taken of on ``day``.

        Returns:
            The hour of the premiums of the CCNL for a share of base
            ``hourly``, else the monthly pay of :meth:`monthly`.

        Raises:
            MissingRuleError: When the run has no hourly base.
        """
        if share.base != "hourly":
            return self.monthly(share.base, share.excluded, share.included)
        if self.hourly is None:
            msg = "the CCNL pays the trasferta on the hour, which the run cannot derive"
            raise MissingRuleError(msg, as_of=day, feature="travel_allowance")
        field = "TravelAllowanceEvent.daily_amount"
        return self.hourly.base(day, field, "travel_allowance", supplement=True).rate

    def resolved(
        self, day: date, *, transfer: bool = False
    ) -> CcnlTravelAllowance | None:
        """Return the CCNL allowance of the employer's section and the category.

        ``transfer`` asks for the pay of a transfer: the months of pay of
        :attr:`CcnlTravelAllowance.relocation_months` may differ by category
        where the trasferta does not.

        Returns:
            The legacy-section allowance for an employer of that section,
            else :attr:`rules`; then the allowance of the employer's
            sub-sector, of the worker's role and of the worker's category
            when the CCNL sets one apart.

        Raises:
            MissingRuleError: When the CCNL has a legacy-section allowance
                and whether the employer belongs to it is unknown, or
                allowances by category and the worker's is unknown.
        """
        rules = self.rules
        if rules is not None and rules.legacy_section is not None:
            if self.legacy is None:
                msg = (
                    "the CCNL pays the trasferta of its legacy section apart: "
                    "state EmployerProfile.legacy_section_applicable"
                )
                raise MissingRuleError(msg, as_of=day, feature="travel_allowance")
            rules = rules.legacy_section if self.legacy else rules
        if rules is not None and self.subsector is not None:
            rules = rules.by_subsector.get(self.subsector, rules)
        if rules is not None:
            rules = self._of_role(rules)
        if rules is None:
            return None
        if self.level_code is not None and self.level_code in rules.by_level:
            return rules.by_level[self.level_code]
        return self._of_category(rules, day, transfer=transfer)

    def _of_category(
        self, rules: CcnlTravelAllowance, day: date, *, transfer: bool
    ) -> CcnlTravelAllowance:
        """Return the allowance of the worker's category.

        Returns:
            The ``by_category`` allowance, else ``rules``; the common one for
            a trasferta of a worker whose category is not stated.

        Raises:
            MissingRuleError: When the category is not stated and the amounts
                differ by category.
        """
        if not rules.by_category:
            return rules
        if self.category is not None:
            return rules.by_category.get(self.category, rules)
        common = None if transfer else _same_trasferta(rules)
        if common is not None:
            return common
        msg = "the CCNL pays the trasferta by category: state the category"
        raise MissingRuleError(msg, as_of=day, feature="travel_allowance")

    def _of_role(self, rules: CcnlTravelAllowance) -> CcnlTravelAllowance:
        """Return the allowance of the worker's role when the CCNL sets one apart.

        Returns:
            The ``by_role`` allowance of the one role of the worker that has
            one, else ``rules``: also for roles not stated.

        Raises:
            InvalidInputError: When the worker holds two roles that each
                have their own allowance.
        """
        held = sorted(role for role in self.roles or () if role in rules.by_role)
        if len(held) > 1:
            msg = (
                f"the worker holds two roles with their own trasferta "
                f"({', '.join(held)}): state the one of the trip"
            )
            raise InvalidInputError(
                msg, field="Employment.roles", feature="travel_allowance"
            )
        return rules.by_role[held[0]] if held else rules

    def in_subsector(self, rules: CcnlTravelAllowance, day: date) -> bool:
        """Return whether the employer's sub-sector has the CCNL allowance.

        Returns:
            ``True`` without sub-sectors, else whether the employer's is one;
            ``False`` for an employer stating none when the other
            sub-sectors agree their diaria (``others_agreed``).

        Raises:
            MissingRuleError: When the allowance is of some sub-sectors and
                the employer's is unknown.
        """
        if not rules.subsectors:
            return True
        if self.subsector is None and rules.others_agreed:
            return False
        if self.subsector is None:
            msg = (
                "the CCNL pays the trasferta to the employers of some "
                "sub-sectors only: state EmployerProfile.subsector"
            )
            raise MissingRuleError(msg, as_of=day, feature="travel_allowance")
        return self.subsector in rules.subsectors

    def _left_out(self, rules: CcnlTravelAllowance) -> bool:
        """Return whether the worker's level has none of the allowance.

        Returns:
            ``True`` for one of ``excluded_levels``.
        """
        return self.hourly is not None and (
            self.hourly.level_code in rules.excluded_levels
        )

    def night(self, event: TravelAllowanceEvent) -> Decimal:
        """Return the CCNL night allowance of the days of the event.

        Returns:
            The amount of :func:`night_amount`; zero without CCNL rules and
            for a level without a trasferta, which the allowance goes with
            (Logistica art. 16: "per ciascuna indennità di trasferta").
        """
        if self.rules is None or self._left_out(self.rules):
            return _ZERO
        return night_amount(event, self.rules, self.ruleset)

    def entitled(self, rules: CcnlTravelAllowance, day: date) -> bool:
        """Return whether the worker has the CCNL allowance by sector, category, role.

        Returns:
            ``True`` without sub-sectors, categories and roles, else whether
            the employer's sub-sector and the worker's category are among
            them and the worker holds one of the roles; ``False`` for a
            worker holding a role whose allowance absorbs the diaria or of a
            level left out or whose diaria is agreed (``agreed_diaria``).

        Raises:
            MissingRuleError: When the allowance is of some sub-sectors,
                categories or roles and the employer's or worker's is unknown.
        """
        level = None if self.hourly is None else self.hourly.level_code
        held = self.roles or frozenset()
        agreed = at_level(rules.agreed_diaria, level, held) is not None
        if not self.in_subsector(rules, day) or agreed or self._left_out(rules):
            return False
        if rules.categories and self.category is None:
            msg = "the CCNL pays the trasferta to some categories only: state it"
            raise MissingRuleError(msg, as_of=day, feature="travel_allowance")
        if rules.roles and self.roles is None:
            msg = "the CCNL pays the trasferta to some roles only: state them"
            raise MissingRuleError(msg, as_of=day, feature="travel_allowance")
        by_category = not rules.categories or self.category in rules.categories
        by_role = not rules.roles or any(role in held for role in rules.roles)
        absorbed = any(role in held for role in rules.absorbing_roles)
        return by_category and by_role and not absorbed
