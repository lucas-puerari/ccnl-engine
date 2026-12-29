"""The ratei of an extra month imported from another payroll.

A takeover states, for each extra month still to pay, the ratei the
previous provider matured up to a day and the part it already paid; the
engine records them as a window whose days it does not know
(:class:`~italian_payroll_engine.extra_month.balance.models.ExtraMonthWindow`).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.validators import (
    reject,
    require_date,
    require_decimal,
    require_int,
)

__all__ = ["ImportedRatei"]

_FEATURE = "opening_balances"
_PATH = "ImportedRatei"
_ZERO = Decimal(0)
_TWELVE = Decimal(12)


def _kind(value: object) -> ExtraMonthKind:
    """Return ``value`` as an extra month: a member or its value.

    Returns:
        The member.
    """
    if isinstance(value, ExtraMonthKind):
        return value
    members = {m.value: m for m in ExtraMonthKind}
    if not isinstance(value, str) or value not in members:
        reject(f"{_PATH}.kind", f"one of {list(members)}", value, feature=_FEATURE)
    return members[value]


@dataclass(frozen=True)
class ImportedRatei:
    """The ratei of one extra month kept by the previous provider.

    Attributes:
        kind: The extra month, a member of :class:`ExtraMonthKind` or its
            value (``"thirteenth"``, ``"fourteenth"``).
        payment_year: Year the extra month is paid in.
        through: Last day the previous provider counted, in the accrual
            window of that payment: the year of the payment or the one
            before.
        matured: Ratei matured by ``through``, 0 to 12.
        liquidated: Ratei of the window already paid, 0 to ``matured``.
        weighted: The ratei of ``matured`` each times the part-time ratio
            it matured at, above 0 and up to ``matured`` (0 with nothing
            matured); ``None`` pays them at the hours of the run that pays
            the extra month.
        insurer_ratei: Part of the INPS and INAIL indemnities paid up to
            ``through`` that stands for these ratei, still to withhold when
            the extra month is paid, for a CCNL that withholds it (Autoscuole
            art. 23 D c. 5); ``0`` when there is none, ``None`` when not
            known: nothing is withheld and the paying run says so.

    Raises:
        InvalidInputError: When a field is not of its type or out of range,
            naming the field.
    """

    kind: ExtraMonthKind
    payment_year: int
    through: date
    matured: Decimal
    liquidated: Decimal = _ZERO
    weighted: Decimal | None = None
    insurer_ratei: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        object.__setattr__(self, "kind", _kind(self.kind))
        require_int(
            self.payment_year,
            f"{_PATH}.payment_year",
            feature=_FEATURE,
            minimum=1900,
            maximum=2999,
        )
        require_date(self.through, f"{_PATH}.through", feature=_FEATURE)
        if self.through.year not in {self.payment_year - 1, self.payment_year}:
            msg = (
                f"through must fall in {self.payment_year - 1} or "
                f"{self.payment_year}, the window of the payment; got {self.through}"
            )
            raise InvalidInputError(msg, field=f"{_PATH}.through", feature=_FEATURE)
        require_decimal(
            self.matured,
            f"{_PATH}.matured",
            feature=_FEATURE,
            minimum=_ZERO,
            maximum=_TWELVE,
        )
        for name in ("liquidated", "weighted"):
            require_decimal(
                getattr(self, name),
                f"{_PATH}.{name}",
                feature=_FEATURE,
                minimum=_ZERO,
                maximum=self.matured,
                optional=name == "weighted",
            )
        require_decimal(
            self.insurer_ratei,
            f"{_PATH}.insurer_ratei",
            feature=_FEATURE,
            minimum=_ZERO,
            optional=True,
        )
        if self.weighted == _ZERO and self.matured > _ZERO:
            msg = (
                f"weighted is 0 for {self.matured} matured ratei: a rateo matures "
                "at hours above zero; state their weight or None for unknown"
            )
            raise InvalidInputError(msg, field=f"{_PATH}.weighted", feature=_FEATURE)

    def window(self) -> ExtraMonthWindow:
        """Return the window the engine records for these ratei.

        Returns:
            The window, its days not known.
        """
        return ExtraMonthWindow(
            kind=self.kind,
            payment_year=self.payment_year,
            through=self.through,
            matured=self.matured,
            liquidated=self.liquidated,
            days_known=False,
            weighted=_ZERO if self.weighted is None else self.weighted,
            unweighted=self.matured if self.weighted is None else _ZERO,
            liquidated_weighted=(
                None
                if self.weighted is None or not self.matured
                else self.liquidated * self.weighted / self.matured
            ),
            insurer_ratei=self.insurer_ratei,
        )
