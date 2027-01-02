"""Internal pay-chain value types for the computation engine."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING, Protocol

from italian_payroll_engine.compensation.allowance.rate.rules import apprentice_share
from italian_payroll_engine.compensation.allowance.term.rules import fixed_term_share
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Callable, Collection
    from datetime import date

    from italian_payroll_engine.compensation.fourteenth.models import FourteenthHours
    from italian_payroll_engine.compensation.models import Allowance

_ZERO = Decimal(0)
#: ``months_threshold`` of the quattordicesima.
_FOURTEENTH = 14


class MonthPeriod(Protocol):
    """Structural protocol for apprenticeship period objects."""

    months_from: int
    months_until: int | None


@dataclass(frozen=True)
class MonthlyPayChain:
    """Full-time monthly pay components of one level on one date.

    ``limitations`` holds the ids of the engine limitations whose code path
    built the chain; every derived chain keeps them, and so
    ``seniority_excluded_from``, the ``months_threshold`` values of the
    extra months the seniority does not enter (14 for a quattordicesima).
    An allowance flagged ``in_kind`` is the value of a benefit provided in
    kind: it stays out of the cash gross (:attr:`allowances_total`) and
    counts in :attr:`in_kind_total`, until :meth:`for_extra_month` pays it
    in cash.  ``seniority_by_category`` marks a seniority left out because it
    depends on a category the run does not know.  ``fourteenth_hours`` is the
    clause of a quattordicesima worth more hours than a month.
    ``seniority_outside_tfr`` is the share of a month of seniority a closed
    list leaves out of the TFR, ``extra_months_outside_tfr`` the thresholds of
    the extra months it leaves out, and ``outside_tfr`` marks the chain of one
    of them.
    """

    base: Decimal
    seniority: Decimal
    allowances: tuple[tuple[Allowance, Decimal], ...]
    limitations: tuple[str, ...] = ()
    seniority_excluded_from: frozenset[int] = frozenset()
    seniority_by_category: bool = False
    fourteenth_hours: FourteenthHours | None = None
    seniority_outside_tfr: Decimal = _ZERO
    extra_months_outside_tfr: frozenset[int] = frozenset()
    outside_tfr: bool = False

    def scaled(self, factor: Decimal) -> MonthlyPayChain:
        """Scale all components by ``factor``.

        Returns:
            A new chain with every component multiplied by ``factor``.
        """
        return replace(
            self,
            base=money(self.base * factor),
            seniority=money(self.seniority * factor),
            allowances=tuple((a, money(v * factor)) for a, v in self.allowances),
        )

    def prorated(
        self, units: Decimal, divisor: Decimal, in_cents: Collection[str] | None = None
    ) -> MonthlyPayChain:
        """Pay ``units`` of the ``divisor`` units of a monthly pay.

        Each component is multiplied by ``units`` before the division, so a
        quota such as fourteen twenty-sixths is rounded once, to the cent;
        a CCNL that prints the pay of one unit names in ``in_cents`` the
        allowances whose unit, with that of the base, is itself in cents.

        Returns:
            A new chain with every component worth ``units / divisor`` of it.
        """

        def paid(monthly: Decimal, *, printed: bool) -> Decimal:
            hour = money(monthly / divisor) if printed else None
            return money(monthly * units / divisor if hour is None else hour * units)

        return replace(
            self,
            base=paid(self.base, printed=in_cents is not None),
            seniority=paid(self.seniority, printed=False),
            allowances=tuple(
                (a, paid(v, printed=a.code in (in_cents or ())))
                for a, v in self.allowances
            ),
        )

    def scaled_for_apprenticeship(
        self, percentage: Decimal, *, seniority_scaled: bool = False
    ) -> MonthlyPayChain:
        """Scale the components a percentage apprenticeship reduces.

        The base salary is always reduced.  The seniority of an apprentice
        is the CCNL apprentice amount, already set for apprentices, so it
        is paid in full: reducing it again would count the apprenticeship
        twice; unless ``seniority_scaled``, a CCNL that pays the level
        increments at the apprenticeship percentage.  An allowance whose
        ``apprenticeship_pct_relevant`` is ``True`` is reduced (on its rate
        when quoted per hour: :func:`apprentice_share`), the others whole.

        Returns:
            A new chain with selectively scaled components.
        """
        return replace(
            self,
            base=money(self.base * percentage),
            seniority=money(self.seniority * percentage)
            if seniority_scaled
            else self.seniority,
            allowances=tuple(
                apprentice_share(a, v, percentage) for a, v in self.allowances
            ),
        )

    def scaled_for_part_time(self, factor: Decimal) -> MonthlyPayChain:
        """Scale only proportionable components by ``factor``.

        Base salary and seniority are always proportionable.  Allowances are
        scaled only when
        :attr:`~italian_payroll_engine.compensation.models.\
Allowance.part_time_proportionable` is
        ``True``; the others retain their full contractual value.

        Returns:
            A new chain with selectively scaled components.
        """
        return replace(
            self,
            base=money(self.base * factor),
            seniority=money(self.seniority * factor),
            allowances=tuple(
                (a, money(v * factor) if a.part_time_proportionable else v)
                for a, v in self.allowances
            ),
        )

    def for_extra_month(self, months_threshold: int) -> MonthlyPayChain:
        """Return a chain containing only allowances eligible for an extra-month run.

        An allowance is included when its ``months_per_year`` is ``None``
        (no restriction) or is at least ``months_threshold``.  Allowances
        paid fewer than ``months_threshold`` times per year (e.g. an EDR paid
        only 12 times in a 13-month contract) are excluded from the run.
        Base salary is always included, the seniority unless the extra
        month is in ``seniority_excluded_from``.  An allowance
        provided in kind is paid in cash in the extra month (CCNL lavoro
        domestico art. 39 c. 1: the tredicesima includes the indennità
        sostitutiva of board and lodging); a ``lodging`` value in kind is
        dropped.  A quattordicesima worth more hours than a month
        (``fourteenth_hours``) pays them on the elements its clause names.
        A closed list of the TFR base that names the extra month takes it
        with every step of the seniority.

        Args:
            months_threshold: Minimum ``months_per_year`` for inclusion.
                Pass the CCNL ``additional_months`` value (13 for tredicesima,
                14 for quattordicesima).

        Returns:
            A filtered :class:`MonthlyPayChain`.
        """
        eligible = tuple(
            (a.in_extra_month(), v)
            for a, v in self.allowances
            if (a.months_per_year is None or a.months_per_year >= months_threshold)
            and not (a.in_kind and a.lodging)
        )
        excluded = months_threshold in self.seniority_excluded_from
        kept = replace(
            self,
            seniority=_ZERO if excluded else self.seniority,
            allowances=eligible,
            seniority_outside_tfr=_ZERO,
            outside_tfr=months_threshold in self.extra_months_outside_tfr,
        )
        longer = self.fourteenth_hours
        if longer is None or months_threshold != _FOURTEENTH:
            return kept
        return replace(
            kept,
            base=money(longer.raised(kept.base)),
            seniority=money(longer.raised(kept.seniority)),
            allowances=tuple(
                (a, money(longer.raised(v)) if longer.covers(a) else v)
                for a, v in kept.allowances
            ),
            fourteenth_hours=None,
        )

    def fourteenth_beyond_month(self) -> Decimal:
        """Return what a whole quattordicesima pays beyond a month.

        Returns:
            The pay of the hours over those of a month, zero for a CCNL whose
            quattordicesima is a monthly pay.
        """
        if self.fourteenth_hours is None:
            return _ZERO
        month = replace(self, fourteenth_hours=None).for_extra_month(_FOURTEENTH)
        whole = self.for_extra_month(_FOURTEENTH)
        pays = [c.base + c.seniority + c.allowances_total for c in (whole, month)]
        return pays[0] - pays[1]

    def for_hire_date(self, hired_on: date | None) -> MonthlyPayChain:
        """Drop the allowances of a cohort the worker does not belong to.

        Returns:
            The chain without the allowances whose ``in_service_on`` is
            before ``hired_on``, or set when ``hired_on`` is unknown.
        """
        return self._keeping(
            lambda a: (
                a.in_service_on is None
                or (hired_on is not None and hired_on <= a.in_service_on)
            )
        )

    def for_weekly_hours(self, weekly_hours: Decimal | None) -> MonthlyPayChain:
        """Drop the allowances of a shorter schedule than the worker's.

        Returns:
            The chain without the allowances whose ``below_weekly_hours`` is
            not above ``weekly_hours``, or set when the hours are not stated.
        """
        return self._keeping(
            lambda a: (
                a.below_weekly_hours is None
                or (weekly_hours is not None and weekly_hours < a.below_weekly_hours)
            )
        )

    def for_apprentice(self, apprentice: bool) -> MonthlyPayChain:
        """Leave out allowances explicitly unavailable to apprentices.

        Returns:
            The chain without allowances excluded for an apprentice.
        """
        return self._keeping(lambda a: not (apprentice and not a.apprentices))

    def for_fixed_term(
        self,
        fixed_term: bool,
        roles: frozenset[str],
        hired_on: date | None,
        as_of: date,
    ) -> MonthlyPayChain:
        """Keep eligible appointment allowances, applying any annual cap.

        Returns:
            A chain with ineligible allowances removed and capped ones
            reduced to the eligible days of this month.
        """
        portions = (
            (a, v, fixed_term_share(a, fixed_term, roles, hired_on, as_of))
            for a, v in self.allowances
        )
        return replace(
            self,
            allowances=tuple(
                (a, v if share == 1 else money(v * share))
                for a, v, share in portions
                if share
            ),
        )

    def _keeping(self, keep: Callable[[Allowance], bool]) -> MonthlyPayChain:
        kept = tuple((a, v) for a, v in self.allowances if keep(a))
        if len(kept) == len(self.allowances):
            return self
        return replace(
            self,
            allowances=kept,
        )

    @property
    def allowances_total(self) -> Decimal:
        """Rounded sum of the allowances paid in cash."""
        return money(sum((v for a, v in self.allowances if not a.in_kind), _ZERO))

    @property
    def absence_total(self) -> Decimal:
        """Rounded sum of the cash allowances the absence quota counts."""
        cash = (v for a, v in self.allowances if not a.in_kind and a.absence_relevant)
        return money(sum(cash, _ZERO))

    @property
    def in_kind_total(self) -> Decimal:
        """Rounded sum of the allowances provided in kind."""
        return money(sum((v for a, v in self.allowances if a.in_kind), _ZERO))

    @property
    def tfr_excluded_total(self) -> Decimal:
        """Rounded sum of the allowances the CCNL leaves out of the TFR.

        Art. 2120 c. 2 c.c.: the TFR counts every sum paid "salvo diversa
        previsione dei contratti collettivi"; the allowances flagged
        ``tfr_relevant`` false are that provision, and so are the steps and
        the extra months a closed list leaves out.
        """
        if self.outside_tfr:
            return self.base + self.seniority + self.allowances_total
        out = self.seniority * self.seniority_outside_tfr
        return money(sum((v for a, v in self.allowances if not a.tfr_relevant), out))


@dataclass(frozen=True)
class ApprenticeshipScaling:
    """Percentage applied to an apprentice's pay chain and what it reduced.

    Attributes:
        percentage: Share of the reference pay due in the current period.
        scaled: Components reduced to ``percentage``: ``base_salary``,
            then the codes of the allowances whose
            ``apprenticeship_pct_relevant`` is true.
        unscaled: Components paid at full value: ``seniority`` when due
            (the apprentice amount; scaled instead where the CCNL reduces
            it), then the codes of the other allowances.
        net_cap_reduction: Base salary taken off by the net cap of the CCNL.
    """

    percentage: Decimal
    scaled: tuple[str, ...]
    unscaled: tuple[str, ...]
    net_cap_reduction: Decimal = _ZERO

    @classmethod
    def of(
        cls,
        chain: MonthlyPayChain,
        percentage: Decimal,
        *,
        seniority_scaled: bool = False,
    ) -> ApprenticeshipScaling:
        """Describe which components of ``chain`` the percentage reduces.

        Mirrors :meth:`MonthlyPayChain.scaled_for_apprenticeship`.

        Args:
            chain: Full-value pay chain of the reference level.
            percentage: Apprenticeship percentage of the current period.
            seniority_scaled: Whether the percentage reduces the seniority.

        Returns:
            The percentage with the scaled and unscaled component codes.
        """
        relevant = tuple(
            a.code for a, _ in chain.allowances if a.apprenticeship_pct_relevant
        )
        seniority = ("seniority",) if chain.seniority else ()
        exempt = tuple(
            a.code for a, _ in chain.allowances if not a.apprenticeship_pct_relevant
        )
        if seniority_scaled:
            return cls(percentage, ("base_salary", *seniority, *relevant), exempt)
        return cls(
            percentage=percentage,
            scaled=("base_salary", *relevant),
            unscaled=seniority + exempt,
        )
