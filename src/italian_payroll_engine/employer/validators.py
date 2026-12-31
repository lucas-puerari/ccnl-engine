"""Validation and normalisation of an :class:`EmployerProfile`."""

from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.compensation.second_level.inputs import (
    check_second_level_elements,
)
from italian_payroll_engine.contribution.inail.types import InailCoverage
from italian_payroll_engine.contribution.zone.models import AgriculturalZone
from italian_payroll_engine.employer.headcount.models import Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.health.stated.inputs import frozen_fund_rates
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.types import FrozenDict
from italian_payroll_engine.validators import (
    parse_enum,
    require_bool,
    require_date,
    require_decimal,
    require_instance,
    require_int,
    require_str,
)
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    check_second_level_rates,
)

if TYPE_CHECKING:
    from italian_payroll_engine.employer.inputs import EmployerProfile

__all__ = ["normalised_fields"]

_FEATURE = "employer"


def _validate_patron_day(day: str | None) -> None:
    """Reject non-calendar dates and non-zero-padded local holiday codes.

    Raises:
        InvalidInputError: When the code is not a valid MM-DD date.
    """
    if day is None:
        return
    field = "EmployerProfile.patron_saint_day"
    require_str(day, field, feature=_FEATURE)
    valid = re.fullmatch(r"[0-9]{2}-[0-9]{2}", day) is not None
    if valid:
        try:
            date(2024, int(day[:2]), int(day[3:]))
        except ValueError:
            valid = False
    if not valid:
        msg = f"{field} must be a valid MM-DD; got {day!r}"
        raise InvalidInputError(msg, field=field, feature=_FEATURE)


def _inail_rate(rate: object) -> Decimal | InailCoverage | None:
    """Return the INAIL rate as stated: a rate per mille or a coverage value.

    Anything else is rejected with an ``InvalidInputError``.

    Returns:
        The non-negative rate, the :class:`InailCoverage` member a string
        names, or ``None``.
    """
    field = "EmployerProfile.inail_rate"
    if isinstance(rate, str):
        return parse_enum(rate, InailCoverage, field, feature=_FEATURE)
    require_decimal(rate, field, feature=_FEATURE, minimum=Decimal(0), optional=True)
    return rate if isinstance(rate, Decimal) else None


def _frozen_options(options: object) -> FrozenDict[str, str]:
    """Return the employer's option choices as an immutable mapping.

    Returns:
        The choices by option code.

    Raises:
        InvalidInputError: When ``options`` is not a mapping of non-blank
            strings to non-blank strings.
    """
    field = "EmployerProfile.options"
    if not isinstance(options, Mapping) or not all(
        isinstance(item, str) and item.strip()
        for pair in options.items()
        for item in pair
    ):
        msg = (
            f"{field} must map option codes to choices, both non-blank "
            f"strings; got {options!r}"
        )
        raise InvalidInputError(msg, field=field, feature=_FEATURE)
    return FrozenDict(options)


def _frozen_joinings(joined: object) -> FrozenDict[str, date]:
    """Return the days the firm joined its funds as an immutable mapping.

    Returns:
        The days by fund code.

    Raises:
        InvalidInputError: When ``joined`` is not a mapping of non-blank
            strings to dates.
    """
    field = "EmployerProfile.funds_joined_on"
    if not isinstance(joined, Mapping) or not all(
        isinstance(code, str)
        and code.strip()
        and isinstance(day, date)
        and not isinstance(day, datetime)
        for code, day in joined.items()
    ):
        msg = f"{field} must map fund codes to dates; got {joined!r}"
        raise InvalidInputError(msg, field=field, feature=_FEATURE)
    return FrozenDict(joined)


def _frozen_shares(shares: object) -> FrozenDict[str, Decimal]:
    """Return the shares of the provincial elements as an immutable mapping.

    Returns:
        The shares by element code.

    Raises:
        InvalidInputError: When ``shares`` is not a mapping of lower snake
            case codes to ``Decimal`` values from 0 to 1.
    """
    field = "EmployerProfile.territorial_shares"
    if not isinstance(shares, Mapping) or not all(
        isinstance(code, str)
        and re.fullmatch(r"[a-z][a-z0-9_]*", code) is not None
        and isinstance(share, Decimal)
        and share.is_finite()
        and 0 <= share <= 1
        for code, share in shares.items()
    ):
        msg = (
            f"{field} must map element codes (lower snake case) to Decimal "
            f"shares from 0 to 1; got {shares!r}"
        )
        raise InvalidInputError(msg, field=field, feature=_FEATURE)
    return FrozenDict(shares)


def _validate_bank_fields(profile: EmployerProfile) -> None:
    """Check optional non-negative hours and overtime amounts."""
    for name in ("bank_service_lapsed_hours", "bank_overtime_hourly_amount"):
        require_decimal(
            getattr(profile, name),
            f"EmployerProfile.{name}",
            feature=_FEATURE,
            minimum=Decimal(0),
            optional=True,
        )


def normalised_fields(profile: EmployerProfile) -> dict[str, object]:
    """Check the fields of ``profile`` and return the normalised ones.

    Returns:
        The enum, set and tuple fields parsed from the raw values, by name.

    Raises:
        InvalidInputError: When a field is not of its type or out of range.
    """
    fixed: dict[str, object] = {}
    require_instance(
        profile.headcount, Headcount, "EmployerProfile.headcount", feature=_FEATURE
    )
    if profile.activity is not None:
        activity = parse_enum(
            profile.activity,
            EmployerActivity,
            "EmployerProfile.activity",
            feature=_FEATURE,
        )
        fixed["activity"] = activity
    if profile.agricultural_zone is not None:
        zone = parse_enum(
            profile.agricultural_zone,
            AgriculturalZone,
            "EmployerProfile.agricultural_zone",
            feature=_FEATURE,
        )
        fixed["agricultural_zone"] = zone
    if profile.inps_sector is not None:
        sector = parse_enum(
            profile.inps_sector,
            TaxSector,
            "EmployerProfile.inps_sector",
            feature=_FEATURE,
        )
        fixed["inps_sector"] = sector
    if profile.public_life_insurance is not None:
        require_bool(
            profile.public_life_insurance,
            "EmployerProfile.public_life_insurance",
            feature=_FEATURE,
        )
    if profile.contractual_funds is not None:
        funds = profile.contractual_funds
        if not isinstance(funds, (set, frozenset)) or not all(
            isinstance(code, str) for code in funds
        ):
            msg = (
                "EmployerProfile.contractual_funds must be a set of fund codes"
                f" (an empty set for none); got {funds!r}"
            )
            raise InvalidInputError(
                msg, field="EmployerProfile.contractual_funds", feature=_FEATURE
            )
        fixed["contractual_funds"] = frozenset(funds)
    for name, check in (
        ("second_level_elements", check_second_level_elements),
        ("second_level_rates", check_second_level_rates),
    ):
        value = check(getattr(profile, name), f"EmployerProfile.{name}")
        fixed[name] = value
    _validate_patron_day(profile.patron_saint_day)
    fixed["options"] = _frozen_options(profile.options)
    fixed["funds_joined_on"] = _frozen_joinings(profile.funds_joined_on)
    fixed["fund_rates"] = frozen_fund_rates(profile.fund_rates)
    fixed["territorial_shares"] = _frozen_shares(profile.territorial_shares)
    fixed["inail_rate"] = _inail_rate(profile.inail_rate)
    require_int(
        profile.flexibility_programme_month,
        "EmployerProfile.flexibility_programme_month",
        feature=_FEATURE,
        minimum=1,
        maximum=12,
        optional=True,
    )
    _validate_bank_fields(profile)
    require_decimal(
        profile.seasonal_rate,
        "EmployerProfile.seasonal_rate",
        feature=_FEATURE,
        minimum=Decimal(0),
        maximum=Decimal(1),
        optional=True,
    )
    require_date(
        profile.platform_presented_on,
        "EmployerProfile.platform_presented_on",
        feature=_FEATURE,
        optional=True,
    )
    require_str(
        profile.subsector,
        "EmployerProfile.subsector",
        feature=_FEATURE,
        non_blank=True,
        optional=True,
    )
    for name in (
        "fis_reduction",
        "cuaf_exemption",
        "provincial_pay_element",
        "second_level_premium",
        "cigs_indotto",
        "building_reduction",
        "sickness_window_counting",
        "permit_carryover",
        "legacy_section_applicable",
        "solidarity_fund_covered",
        "extra_legem_fund_member",
    ):
        value = getattr(profile, name)
        if value is not None:
            require_bool(value, f"EmployerProfile.{name}", feature=_FEATURE)
    return fixed
