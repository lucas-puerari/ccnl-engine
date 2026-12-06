"""Service lodging of a worker bound to live in it.

A porter with a service lodging (Portieri art. 119 c. 1 lett. e-g: profiles
A2, A4, A7 and A9) takes the lodging free, with 40 kWh of electricity, the
water and, where the building has a central system, the heating.  The CCNL
values them for the TFR only (art. 134 c. 3-4).  The tax and contribution
value is the fringe benefit of art. 51 c. 4 lett. c TUIR: for a lodging
granted with the duty of living in it, 30% of the rendita catastale plus
every expense of the lodging the employer bears, utilities included, less
what the worker pays for it ("ad esempio, quello concesso al portiere di uno
stabile": Min. Finanze circ. 326/E of 23 December 1997, par. 2.3.2.3).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from ccnl_engine.validators import parse_enum, require_decimal

__all__ = ["LodgingHeating", "ServiceLodging"]

_FEATURE = "service_lodging"
_SHARE = Decimal("0.30")
_MONTHS = Decimal(12)
_ZERO = Decimal(0)


class LodgingHeating(StrEnum):
    """How the service lodging is heated (Portieri art. 119).

    Attributes:
        CENTRAL: By the central system of the building, in kind (c. 1
            lett. g): its conventional value enters the TFR.
        SUBSTITUTE: Not heated though the building has a central system:
            the employer pays the indennità sostitutiva of c. 2 instead.
        AUTONOMOUS: By an autonomous system, whose cost the employer
            refunds (c. 3).
    """

    CENTRAL = "central"
    SUBSTITUTE = "substitute"
    AUTONOMOUS = "autonomous"


@dataclass(frozen=True)
class ServiceLodging:
    """The service lodging of the worker, for its TFR and fringe values.

    Attributes:
        heating: How the lodging is heated; only a central system keeps the
            conventional heating value in the TFR base.
        cadastral_income: Annual rendita catastale of the lodging, as
            recorded in the land registry.  ``None`` means not known: the
            fringe benefit is not computed and the run carries a notice.
        employer_expenses: Annual expenses of the lodging the employer
            bears, utilities included (electricity, water, heating, waste
            tax, condominium), other than those the rendita already counts.
            ``None`` means not known, as for ``cadastral_income``.
        rent_paid: Annual amount the worker pays for the lodging, paid or
            withheld; zero for the free lodging of art. 119 c. 1 lett. e.

    Raises:
        InvalidInputError: When ``heating`` names no regime or an amount is
            not a decimal of at least zero.
    """

    heating: LodgingHeating
    cadastral_income: Decimal | None = None
    employer_expenses: Decimal | None = None
    rent_paid: Decimal = _ZERO

    def __post_init__(self) -> None:  # noqa: D105
        heating = parse_enum(
            self.heating, LodgingHeating, "ServiceLodging.heating", feature=_FEATURE
        )
        object.__setattr__(self, "heating", heating)
        for name in ("cadastral_income", "employer_expenses", "rent_paid"):
            require_decimal(
                getattr(self, name),
                f"ServiceLodging.{name}",
                feature=_FEATURE,
                minimum=_ZERO,
                optional=name != "rent_paid",
            )

    @property
    def monthly_fringe(self) -> Decimal | None:
        """Monthly fringe value of the lodging, ``None`` when not known.

        Returns:
            30% of the rendita plus the employer expenses less the rent, a
            year's value over 12, at least zero; ``None`` without the
            rendita or the expenses.
        """
        if self.cadastral_income is None or self.employer_expenses is None:
            return None
        annual = self.cadastral_income + self.employer_expenses - self.rent_paid
        return max(annual, _ZERO) * _SHARE / _MONTHS
