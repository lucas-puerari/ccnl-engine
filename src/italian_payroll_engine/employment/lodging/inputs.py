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

The engine adds that fringe benefit itself: a caller who states the lodging
here sends no :class:`~italian_payroll_engine.variable_pay.inputs.FringeEvent` for it,
or the benefit is counted twice (a fringe event carries no marker of what it
values).  The extra allowances of art. 115 (lifts, staircases, intercoms,
cleaning, boilers, mail, door, standby, entrances, keys) depend on the
building: state each as an ``Employment.individual_elements`` entry.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import cast

from italian_payroll_engine.collection.validators import frozenset_of
from italian_payroll_engine.validators import (
    parse_enum,
    require_date,
    require_decimal,
    require_int,
)

__all__ = ["LodgingHeating", "ServiceLodging"]

_FEATURE = "service_lodging"
_SHARE = Decimal("0.30")
_MONTHS = Decimal(12)
_ZERO = Decimal(0)


def _month(value: object, path: str) -> int:
    """Return ``value`` as a month number.

    Returns:
        The month, from 1 to 12.
    """
    require_int(value, path, feature=_FEATURE, minimum=1, maximum=12)
    return cast("int", value)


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
        heating_months: Months (1-12) of the heating period of the
            building's climate zone (DPR 412/1993 art. 9), in which the
            indennità sostitutiva of an unheated lodging is paid (art. 119
            c. 2, EUR 33.96 a month).  ``None`` means not known: no
            substitute is paid and the run carries a notice.
        autonomous_heating_refund: Monthly refund of the heating of an
            autonomous system (art. 119 c. 3), analytic by C.P.N. 1/2019, so
            stated by the employer; ``None`` means not known (a notice).  It
            is pay, out of the TFR (a refund of expenses, art. 2120 c.c.);
            do not count it again in ``employer_expenses``.
        lodging_from: First day the worker takes the lodging, when agreed
            later than the hire (art. 33 c. 2: during the probation or until
            the lodging is free); before it the indennità sostitutiva of EUR
            123.31 a month is paid instead of the values in kind.  ``None``:
            the lodging is taken from the hire.
        non_resident_rooms: Rooms (vani) of the lodging of a substitute who
            does not live with the porter (art. 27 c. 5): EUR 11.50 a room
            a month, the heating substitute in ``heating_months`` and the
            ``energy_substitute`` replace the values in kind.  ``None``: the
            worker lives in the lodging.
        energy_substitute: Monthly value of 40 kWh at the first band of the
            supplier (art. 27 c. 5, Tables A to A-quater), for a non-resident
            substitute; ``None`` means not known (a notice).

    Raises:
        InvalidInputError: When ``heating`` names no regime or an amount is
            not a decimal of at least zero.
    """

    heating: LodgingHeating
    cadastral_income: Decimal | None = None
    employer_expenses: Decimal | None = None
    rent_paid: Decimal = _ZERO
    heating_months: frozenset[int] | None = None
    autonomous_heating_refund: Decimal | None = None
    lodging_from: date | None = None
    non_resident_rooms: int | None = None
    energy_substitute: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        heating = parse_enum(
            self.heating, LodgingHeating, "ServiceLodging.heating", feature=_FEATURE
        )
        object.__setattr__(self, "heating", heating)
        for name in (
            "cadastral_income",
            "employer_expenses",
            "rent_paid",
            "autonomous_heating_refund",
            "energy_substitute",
        ):
            require_decimal(
                getattr(self, name),
                f"ServiceLodging.{name}",
                feature=_FEATURE,
                minimum=_ZERO,
                optional=name != "rent_paid",
            )
        if self.heating_months is not None:
            months = frozenset_of(
                self.heating_months,
                "ServiceLodging.heating_months",
                _month,
                feature=_FEATURE,
            )
            object.__setattr__(self, "heating_months", months)
        require_date(
            self.lodging_from,
            "ServiceLodging.lodging_from",
            feature=_FEATURE,
            optional=True,
        )
        if self.non_resident_rooms is not None:
            require_int(
                self.non_resident_rooms,
                "ServiceLodging.non_resident_rooms",
                feature=_FEATURE,
                minimum=1,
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
