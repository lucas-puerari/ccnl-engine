"""Result of deriving a contractual hourly base from sourced pay elements."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from collections.abc import Collection


@dataclass(frozen=True)
class HourlyBase:
    """The hourly rate of a CCNL on one day and what it is made of.

    Attributes:
        rate: ``monthly / divisor``, unrounded.
        monthly: Sum of the monthly pay elements.
        divisor: Hourly divisor of the CCNL in force on the day.
        method: The elements the CCNL names.
        components: Each element and its full-time monthly amount.
        individual: ``included`` when the worker's individual elements
            are among :attr:`components`, ``not_included`` when the CCNL
            leaves them out, ``none`` without any.
        direct: Whether the rate is printed as an hourly minimum, rather
            than derived from monthly pay. The monthly and divisor fields
            are placeholders in that case and are not reported as inputs.
        hour_divisor: Divisor of the paid hour, when the rate is that of a
            maggiorazione with a divisor of its own; ``None`` for the same.
        hour_only: Monthly pay of the hour a maggiorazione does not count.
    """

    rate: Decimal
    monthly: Decimal
    divisor: Decimal
    method: HourlyBaseMethod
    components: tuple[tuple[str, Decimal], ...]
    individual: str = "none"
    direct: bool = False
    hour_divisor: Decimal | None = None
    hour_only: Decimal = Decimal(0)

    @property
    def hour_rate(self) -> Decimal:
        """The rate the hour itself is paid at, apart from its maggiorazione."""
        if self.hour_divisor is None:
            return self.rate + self.hour_only / self.divisor
        return (self.monthly + self.hour_only) / self.hour_divisor

    def without(self, codes: Collection[str]) -> HourlyBase:
        """Return the base without the elements of ``codes``.

        Returns:
            The rate and the monthly pay of the other elements, the base
            unchanged when it has none of them.
        """
        parts = tuple((code, v) for code, v in self.components if code not in codes)
        if parts == self.components:
            return self
        monthly = sum((v for _, v in parts), Decimal(0))
        return replace(
            self, components=parts, monthly=monthly, rate=monthly / self.divisor
        )

    def for_premium(self, codes: Collection[str]) -> HourlyBase:
        """Return the base of a maggiorazione, ``codes`` kept for the hour alone.

        Returns:
            The base without them, their monthly pay in :attr:`hour_only`.
        """
        premium = self.without(codes)
        return replace(premium, hour_only=self.monthly - premium.monthly)

    def paying(self, hour: HourlyBase) -> HourlyBase:
        """Return this base of a maggiorazione, the hour itself paid as ``hour``.

        Returns:
            The base with the monthly pay ``hour`` has more in :attr:`hour_only`.
        """
        return replace(self, hour_only=hour.monthly - self.monthly)

    def over(self, premium_divisor: Decimal | None) -> HourlyBase:
        """Return the base of a maggiorazione with a divisor of its own.

        Returns:
            The same monthly pay over ``premium_divisor``, the hour keeping
            its own divisor; the base unchanged without one.
        """
        if premium_divisor is None:
            return self
        return replace(
            self,
            rate=self.monthly / premium_divisor,
            divisor=premium_divisor,
            hour_divisor=self.divisor,
        )

    def plus(self, code: str, amount: Decimal) -> HourlyBase:
        """Return the base with one more monthly element.

        Returns:
            The base unchanged for a zero amount.
        """
        if not amount:
            return self
        monthly = self.monthly + amount
        return replace(
            self,
            rate=monthly / self.divisor,
            monthly=monthly,
            components=(*self.components, (code, amount)),
        )

    def inputs(self) -> dict[str, Decimal | str]:
        """Return the decision inputs that show how the rate was built.

        Returns:
            The method, each component, the monthly sum, the divisor, the
            rate and the individual elements left out.
        """
        if self.direct:
            return {
                "hourly_base_method": self.method.value,
                "hourly_minimum": self.rate,
                "hourly_base_rate": self.rate,
                "individual_elements": self.individual,
            }
        return {
            "hourly_base_method": self.method.value,
            **{f"hourly_base[{name}]": amount for name, amount in self.components},
            "hourly_base_monthly": self.monthly,
            "hourly_divisor": self.divisor,
            "hourly_base_rate": self.rate,
            "individual_elements": self.individual,
        }
