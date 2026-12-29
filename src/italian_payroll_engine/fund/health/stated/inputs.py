"""The rate the employer states for a fund whose measure the CCNL leaves out.

Commercio art. 259: the contributo di assistenza contrattuale is owed "nella
misura e con le modalità previste da appositi accordi e regolamenti".  The
contract prints no rate, so the employer that pays it states the rate of the
agreement it applies (``EmployerProfile.fund_rates``).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from italian_payroll_engine.types import FrozenDict
from italian_payroll_engine.validators import parse_enum, reject, require_decimal

__all__ = ["FundRate", "FundRateBase", "frozen_fund_rates"]

_FEATURE = "employer"


class FundRateBase(StrEnum):
    """What a stated rate is a share of.

    Values:
        MINIMUM: The paga base and the allowances the fund names (Commercio:
            contingenza and EDR, terzo elemento nazionale).
        MONTHLY_PAY: The whole gross pay of the run.
        INPS_PAY: The pay the INPS contributions are due on (operai agricoli
            art. 88: INPS or the provincial body collects it with them).
    """

    MINIMUM = "minimum"
    MONTHLY_PAY = "monthly_pay"
    INPS_PAY = "inps_pay"


@dataclass(frozen=True, slots=True)
class FundRate:
    """The shares of a fund, by the agreement the employer applies.

    Attributes:
        employer: Share of the employer, ``Decimal("0.012")`` for 1.20%.
        worker: Share withheld from the worker; zero for none.
        base: The pay the shares are read on.

    Raises:
        InvalidInputError: When a share is not a ``Decimal`` from 0 to 1 or
            ``base`` is not a :class:`FundRateBase` value.
    """

    employer: Decimal
    worker: Decimal
    base: FundRateBase

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("employer", "worker"):
            require_decimal(
                getattr(self, name),
                f"FundRate.{name}",
                feature=_FEATURE,
                minimum=Decimal(0),
                maximum=Decimal(1),
            )
        base = parse_enum(self.base, FundRateBase, "FundRate.base", feature=_FEATURE)
        object.__setattr__(self, "base", base)


def frozen_fund_rates(rates: object) -> FrozenDict[str, FundRate]:
    """Return the stated rates as an immutable mapping.

    Anything but a mapping of non-blank codes to :class:`FundRate` is
    rejected with an ``InvalidInputError``.

    Returns:
        The rates by fund code.
    """
    if not isinstance(rates, Mapping) or not all(
        isinstance(code, str) and code.strip() and isinstance(rate, FundRate)
        for code, rate in rates.items()
    ):
        reject(
            "EmployerProfile.fund_rates",
            "a mapping of fund codes to FundRate",
            rates,
            feature=_FEATURE,
        )
    return FrozenDict(rates)
