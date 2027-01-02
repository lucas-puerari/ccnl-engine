"""Balances of paid leave carried across runs and years.

Each bucket of leave (:class:`~italian_payroll_engine.leave.types.LeaveBucket`) has one
:class:`LeaveBalance` per year of accrual (or per month for a rolling overtime
bank): the days or hours accrued, taken and paid. Both are kept in twelfths
(the accrual is the yearly entitlement of each month credited, summed) so
that ten months of 26 days are exactly
260 twelfths: the residual is divided by twelve and rounded only when it is
paid.  The :class:`LeaveAccount` of the employment
lives in the competence state
(:class:`~italian_payroll_engine.balance.competence.models.EmploymentAccrualState`),
carried unchanged across tax years.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING, final

from italian_payroll_engine.amount.policies import in_engine_context
from italian_payroll_engine.collection.validators import items_of_type, tuple_of
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.hours.rules import (
    HoursLots,
    check_hours_lots,
    credited_hours,
    hours_credited,
    hours_left,
    hours_lots,
    split_hours,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.validators import (
    parse_enum,
    require_bool,
    require_date,
    require_decimal,
    require_int,
)

if TYPE_CHECKING:
    from datetime import date

__all__ = ["LeaveAccount", "LeaveBalance"]

_FEATURE = "leave"
_ZERO = Decimal(0)
_TWELVE = Decimal(12)
_ORDER = {bucket: index for index, bucket in enumerate(LeaveBucket)}


@final
@dataclass(frozen=True)
class LeaveBalance:
    """Leave of one bucket accrued in one year: accrued, taken and paid.

    Attributes:
        bucket: The bucket of leave.
        year: Calendar year the leave accrued in; where the leave year starts
            in another month (``FerieAccrual.first_month``), the year it ends
            in, opening balances too: 2027 for September 2026 to August 2027.
        accrued_twelfths: Twelve times the days or hours accrued: the
            yearly entitlement of each month credited, summed.
        taken_twelfths: Twelve times the days or hours taken against the
            balance.
        settled: Whether the residual was paid (at the end of the
            employment): a settled balance has no residual left.
        exact: Whether every month credited was computed from known facts
            and sourced rules; ``False`` when a month rests on an estimate
            (a month fraction the CCNL text does not rule on, an unknown
            seniority or hire date, an absence of unstated effect).
        fraction_days: Days of the fractions of month of the year summed,
            under a CCNL that cumulates them (``MonthCredit.CUMULATED``).
        hours_twelfths: Twelve times the days left, each at the part-time ratio
            of its month (``LeaveRules.period_hours``); ``None`` when not kept.
        premium_twelfths: Twelve times the hours left of an overtime bank,
            each times the premium of its kind (``OvertimeBank.kind_premiums``);
            ``None`` when the bank does not price its hours by kind.
        premium_lots: Twelve times the hours banked and their premium, in the
            order they were banked; the hours taken leave from the first.
        hours_lots: Ferie remaining at each working time, oldest first as
            (twelfths of days, weekly hours / full-time weekly hours). A ratio
            of ``None`` or an unlabelled remainder uses current pay. With
            ``None`` the legacy ``hours_twelfths`` is used when present.
        hours_changed: An imported balance may flag a change of hours when
            some of its accrual ratios are not known.
        accrual_month: Calendar month the rolling bank hours were worked;
            ``None`` for annual balances or unknown opening bank vintage.

    Raises:
        InvalidInputError: When a field is not of its type, the year is not
            plausible or an amount is negative.
    """

    bucket: LeaveBucket
    year: int
    accrued_twelfths: Decimal
    taken_twelfths: Decimal
    settled: bool = False
    exact: bool = True
    fraction_days: int = 0
    hours_twelfths: Decimal | None = None
    premium_twelfths: Decimal | None = None
    premium_lots: tuple[tuple[Decimal, Decimal], ...] = ()
    hours_lots: HoursLots | None = None
    hours_changed: bool = False
    accrual_month: int | None = None

    def __post_init__(self) -> None:  # noqa: D105
        bucket = parse_enum(
            self.bucket, LeaveBucket, "LeaveBalance.bucket", feature=_FEATURE
        )
        object.__setattr__(self, "bucket", bucket)
        require_int(
            self.year, "LeaveBalance.year", feature=_FEATURE, minimum=1900, maximum=2999
        )
        for name in (
            "accrued_twelfths",
            "taken_twelfths",
            "hours_twelfths",
            "premium_twelfths",
        ):
            require_decimal(
                getattr(self, name),
                f"LeaveBalance.{name}",
                feature=_FEATURE,
                minimum=_ZERO,
                optional=name in {"hours_twelfths", "premium_twelfths"},
            )
        for hours, rate in self.premium_lots:
            require_decimal(
                hours,
                "LeaveBalance.premium_lots.hours",
                feature=_FEATURE,
                minimum=_ZERO,
            )
            require_decimal(
                rate, "LeaveBalance.premium_lots.rate", feature=_FEATURE, minimum=_ZERO
            )
        check_hours_lots(self)
        require_bool(self.hours_changed, "LeaveBalance.hours_changed", feature=_FEATURE)
        if self.accrual_month is not None:
            require_int(
                self.accrual_month,
                "LeaveBalance.accrual_month",
                feature=_FEATURE,
                minimum=1,
                maximum=12,
            )
            if self.bucket is not LeaveBucket.BANCA_ORE:
                msg = "only overtime bank balances can have an accrual month"
                raise InvalidInputError(
                    msg, field="LeaveBalance.accrual_month", feature=_FEATURE
                )
        require_bool(self.settled, "LeaveBalance.settled", feature=_FEATURE)
        require_bool(self.exact, "LeaveBalance.exact", feature=_FEATURE)
        require_int(
            self.fraction_days,
            "LeaveBalance.fraction_days",
            feature=_FEATURE,
            minimum=0,
            maximum=366,
        )

    @property
    @in_engine_context
    def accrued(self) -> Decimal:
        """Days or hours accrued: :attr:`accrued_twelfths` over twelve."""
        return self.accrued_twelfths / _TWELVE

    @property
    @in_engine_context
    def taken(self) -> Decimal:
        """Days or hours taken: :attr:`taken_twelfths` over twelve."""
        return self.taken_twelfths / _TWELVE

    @property
    @in_engine_context
    def residual_twelfths(self) -> Decimal:
        """Twelve times the residual, zero once settled; negative when overdrawn."""
        if self.settled:
            return _ZERO
        return self.accrued_twelfths - self.taken_twelfths

    @property
    @in_engine_context
    def residual(self) -> Decimal:
        """Days or hours left: accrued less taken, zero once paid."""
        return self.residual_twelfths / _TWELVE

    @property
    @in_engine_context
    def paid(self) -> Decimal:
        """Days or hours paid at the settlement, zero before it."""
        if not self.settled:
            return _ZERO
        return (self.accrued_twelfths - self.taken_twelfths) / _TWELVE


@final
@dataclass(frozen=True)
class LeaveAccount:
    """Leave balances of an employment, keyed by bucket and accrual period.

    Attributes:
        balances: The balances, ordered by bucket, year and accrual month
            (annual balances first within their year).
        known: Whether the balances hold every day and hour of leave of the
            employment: ``False`` for balances imported without the leave
            of the previous provider, which leaves the residual paid at the
            end of the employment unknown.
        insurer_ferie: Part of the INAIL indemnities for ferie still to take,
            which a CCNL may withhold as they are taken (Autoscuole art. 23 D
            c. 5); ``None`` when not known, or after a run of a CCNL without
            the clause, which needs no such part.
        weekly_absent_days: Recorded non-work dates still relevant to a worked
            week that closes after this run; empty without such a credit.

    Raises:
        InvalidInputError: When a balance is not a :class:`LeaveBalance`,
            two share a bucket and accrual period, or they are out of order.
    """

    balances: tuple[LeaveBalance, ...] = ()
    known: bool = True
    insurer_ferie: Decimal | None = _ZERO
    weekly_absent_days: tuple[date, ...] = ()

    def __post_init__(self) -> None:  # noqa: D105
        path = "LeaveAccount.balances"
        balances = tuple_of(
            self.balances,
            path,
            items_of_type(LeaveBalance, feature=_FEATURE),
            feature=_FEATURE,
        )
        keys = [_key(b) for b in balances]
        if keys != sorted(set(keys)):
            msg = (
                "leave balances must be one per bucket and accrual period, in "
                "bucket, year and month order"
            )
            raise InvalidInputError(msg, field=path, feature=_FEATURE)
        object.__setattr__(self, "balances", balances)
        require_bool(self.known, "LeaveAccount.known", feature=_FEATURE)
        for day in self.weekly_absent_days:
            require_date(day, "LeaveAccount.weekly_absent_days", feature=_FEATURE)
        require_decimal(
            self.insurer_ferie,
            "LeaveAccount.insurer_ferie",
            feature=_FEATURE,
            minimum=_ZERO,
            optional=True,
        )

    def balance(
        self, bucket: LeaveBucket, year: int, accrual_month: int | None = None
    ) -> LeaveBalance:
        """Return the balance for the given bucket and accrual period.

        Returns:
            The balance, empty when none is recorded.
        """
        key = (_ORDER[bucket], year, accrual_month or 0)
        return next(
            (b for b in self.balances if _key(b) == key),
            LeaveBalance(bucket, year, _ZERO, _ZERO, accrual_month=accrual_month),
        )

    def with_balances(self, *changed: LeaveBalance) -> LeaveAccount:
        """Return the account with ``changed`` in place of their accrual periods.

        Returns:
            A new account, its balances in order.
        """
        replaced = {_key(b): b for b in (*self.balances, *changed)}
        return replace(self, balances=tuple(replaced[k] for k in sorted(replaced)))

    def credited(
        self,
        bucket: LeaveBucket,
        year: int,
        twelfths: Decimal,
        *,
        exact: bool,
        fraction_days: int | None = None,
        ratio: Decimal | None = None,
        premium: Decimal | None = None,
        ferie_ratio: Decimal | None = None,
        accrual_month: int | None = None,
    ) -> LeaveAccount:
        """Return the account with ``twelfths`` accrued on ``bucket`` in ``year``.

        Returns:
            A new account; the balance turns inexact with an inexact month,
            and keeps ``fraction_days`` when given and the hours of the month
            when its part-time ``ratio`` is.
        """
        current = self.balance(bucket, year, accrual_month)
        held = current.hours_twelfths if current in self.balances else _ZERO
        return self.with_balances(
            replace(
                current,
                accrued_twelfths=current.accrued_twelfths + twelfths,
                exact=current.exact and exact,
                fraction_days=(
                    current.fraction_days if fraction_days is None else fraction_days
                ),
                hours_lots=credited_hours(current, twelfths, ferie_ratio),
                hours_twelfths=hours_credited(
                    current.residual_twelfths, held, twelfths, ratio
                ),
                premium_twelfths=(
                    None
                    if premium is None
                    else (current.premium_twelfths or _ZERO) + twelfths * premium
                ),
                premium_lots=(
                    current.premium_lots
                    if premium is None
                    else (*current.premium_lots, (twelfths, premium))
                ),
            )
        )

    def taken(
        self,
        bucket: LeaveBucket,
        year: int,
        quantity: Decimal,
        *,
        accrual_month: int | None = None,
    ) -> LeaveAccount:
        """Return the account with ``quantity`` of ``bucket`` taken in ``year``.

        The oldest balance with a residual is taken first, up to it; the rest
        from the balance of ``year``, overdrawn by leave granted in advance.
        A rolling bank can only use hours already credited.

        Returns:
            A new account.

        Raises:
            InvalidInputError: When every balance of ``bucket`` was already
                paid, or the rolling bank has insufficient credited hours.
        """
        own = [b for b in self.balances if b.bucket is bucket]
        if own and all(b.settled for b in own):
            msg = f"every {bucket} balance was already paid: none is left to take"
            raise InvalidInputError(msg, field="LeaveTakenEvent", feature=_FEATURE)
        left = quantity * _TWELVE
        changed: list[LeaveBalance] = []
        through = (year, accrual_month or 0)
        for item in own:
            room = item.residual_twelfths
            if _key(item)[1:] >= through or left <= _ZERO or room <= _ZERO:
                continue
            used = min(room, left)
            changed.append(_less(item, used))
            left -= used
        account = self.with_balances(*changed)
        if left > _ZERO:
            current = account.balance(bucket, year, accrual_month)
            if accrual_month is not None and left > current.residual_twelfths:
                msg = "rolling overtime bank has insufficient accrued hours"
                raise InvalidInputError(
                    msg, field="LeaveTakenEvent.quantity", feature=_FEATURE
                )
            account = account.with_balances(_less(current, left))
        return account

    def settled(self) -> LeaveAccount:
        """Return the account with every balance settled.

        Returns:
            A new account whose balances have no residual left.
        """
        return self.with_balances(*(replace(b, settled=True) for b in self.balances))

    def unsettled(self) -> tuple[LeaveBalance, ...]:
        """Return the balances not yet settled.

        Returns:
            The balances whose residual is still due, in order.
        """
        return tuple(b for b in self.balances if not b.settled)


def _less(balance: LeaveBalance, used: Decimal) -> LeaveBalance:
    held = hours_left(balance.residual_twelfths, balance.hours_twelfths, used)
    kept_hours = (
        split_hours(hours_lots(balance), used)[1] if balance.hours_lots else None
    )
    if kept_hours is not None and held is not None:
        held = sum(
            (days * ratio for days, ratio in kept_hours if ratio is not None), _ZERO
        )
    bonus = hours_left(balance.residual_twelfths, balance.premium_twelfths, used)
    lots = balance.premium_lots
    if lots:
        left = used
        kept: list[tuple[Decimal, Decimal]] = []
        for hours, rate in lots:
            consumed = min(hours, left)
            if hours > consumed:
                kept.append((hours - consumed, rate))
            left -= consumed
        lots = tuple(kept)
        bonus = sum((hours * rate for hours, rate in lots), _ZERO)
    taken = balance.taken_twelfths + used
    return replace(
        balance,
        taken_twelfths=taken,
        hours_twelfths=held,
        hours_lots=kept_hours,
        premium_twelfths=bonus,
        premium_lots=lots,
    )


def _key(balance: LeaveBalance) -> tuple[int, int, int]:
    """Order annual balances before monthly balances within a year.

    Returns:
        The bucket order, year and month (zero for annual balances).
    """
    return (_ORDER[balance.bucket], balance.year, balance.accrual_month or 0)
