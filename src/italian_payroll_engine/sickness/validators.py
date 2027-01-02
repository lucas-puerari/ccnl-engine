"""Validation of a sickness episode as the caller states it."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.agricultural.inputs import AgriculturalDays
from italian_payroll_engine.sickness.base.inputs import (
    InpsSicknessBase,
    SpettacoloSicknessBase,
)
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.validators import (
    require_bool,
    require_date,
    require_decimal,
    require_instance,
    require_int,
    require_str,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["validate_episode"]

_FEATURE = "sickness"
_OWNER = "SicknessEpisode"


def _validate_certificate(episode: SicknessEpisode) -> None:
    """Validate the known certificate end against the processed days.

    Raises:
        InvalidInputError: When the date is invalid or precedes the episode end.
    """
    if episode.same_episode_certified_on is not None:
        require_date(
            episode.same_episode_certified_on,
            f"{_OWNER}.same_episode_certified_on",
            feature=_FEATURE,
        )
    if episode.certified_until is None:
        return
    require_date(episode.certified_until, f"{_OWNER}.certified_until", feature=_FEATURE)
    if episode.certified_until < episode.ended_on:
        msg = f"{_OWNER}.certified_until must not precede ended_on"
        raise InvalidInputError(
            msg, field=f"{_OWNER}.certified_until", feature=_FEATURE
        )


def _validate_medical_visit(episode: SicknessEpisode) -> None:
    """Require positive hours on a single dated appointment in the history.

    Raises:
        InvalidInputError: When the hours or the recorded span are invalid.
    """
    name = f"{_OWNER}.medical_visit_hours"
    hours = episode.medical_visit_hours
    require_decimal(hours, name, feature=_FEATURE, positive=True, optional=True)
    if hours is not None and episode.started_on != episode.ended_on:
        msg = "An hourly medical visit must be recorded on a single date"
        raise InvalidInputError(msg, field=name, feature=_FEATURE)


def validate_episode(episode: SicknessEpisode) -> None:
    """Reject an episode whose fields are malformed or inconsistent.

    Raises:
        InvalidInputError: As
        :class:`~italian_payroll_engine.sickness.models.SicknessEpisode`
            documents.
    """
    require_str(
        episode.episode_id, f"{_OWNER}.episode_id", feature=_FEATURE, non_blank=True
    )
    require_date(episode.started_on, f"{_OWNER}.started_on", feature=_FEATURE)
    require_date(episode.ended_on, f"{_OWNER}.ended_on", feature=_FEATURE)
    _validate_certificate(episode)
    _validate_medical_visit(episode)
    require_str(
        episode.relapse_of,
        f"{_OWNER}.relapse_of",
        feature=_FEATURE,
        non_blank=True,
        optional=True,
    )
    require_bool(episode.thermal_cure, f"{_OWNER}.thermal_cure", feature=_FEATURE)
    if episode.inps_recognized is not None:
        require_bool(
            episode.inps_recognized,
            f"{_OWNER}.inps_recognized",
            feature=_FEATURE,
        )
    _validate_reference_wages(episode)
    require_decimal(
        episode.unjustified_absence_hours_before,
        f"{_OWNER}.unjustified_absence_hours_before",
        feature=_FEATURE,
        minimum=Decimal(0),
        optional=True,
    )
    require_decimal(
        episode.prior_normal_net_monthly_pay,
        f"{_OWNER}.prior_normal_net_monthly_pay",
        feature=_FEATURE,
        minimum=Decimal(0),
        optional=True,
    )
    require_decimal(
        episode.waiting_monthly_global_addition,
        f"{_OWNER}.waiting_monthly_global_addition",
        feature=_FEATURE,
        minimum=Decimal(0),
        optional=True,
    )
    require_decimal(
        episode.wage_guarantee_net,
        f"{_OWNER}.wage_guarantee_net",
        feature=_FEATURE,
        minimum=Decimal(0),
        optional=True,
    )
    for name in ("short_absence_exempt", "during_notice", "in_wage_guarantee"):
        if getattr(episode, name) is not None:
            require_bool(getattr(episode, name), f"{_OWNER}.{name}", feature=_FEATURE)
    require_int(
        episode.daily_contributions,
        f"{_OWNER}.daily_contributions",
        feature=_FEATURE,
        minimum=0,
        maximum=1000,
        optional=True,
    )
    require_int(
        episode.prior_worked_days,
        f"{_OWNER}.prior_worked_days",
        feature=_FEATURE,
        minimum=0,
        maximum=366,
        optional=True,
    )
    require_int(
        episode.prior_inps_days_in_year,
        f"{_OWNER}.prior_inps_days_in_year",
        feature=_FEATURE,
        minimum=0,
        maximum=366,
        optional=True,
    )
    require_int(
        episode.continuous_work_days_before,
        f"{_OWNER}.continuous_work_days_before",
        feature=_FEATURE,
        minimum=0,
        optional=True,
    )
    for flag in (
        "serious_illness",
        "service_cause",
        "intensive_support_disability_illness",
        "periodic_check",
        "has_dependants",
    ):
        value = getattr(episode, flag)
        if value is not None:
            require_bool(value, f"{_OWNER}.{flag}", feature=_FEATURE)
    _validate_serious(episode)
    for first, last in episode.hospital_stays or ():
        require_date(first, f"{_OWNER}.hospital_stays", feature=_FEATURE)
        require_date(last, f"{_OWNER}.hospital_stays", feature=_FEATURE)
        if not episode.started_on <= first <= last <= episode.ended_on:
            msg = (
                f"{_OWNER}.hospital_stays: the stay {first} - {last} must lie "
                f"within the episode {episode.started_on} - {episode.ended_on}"
            )
            raise InvalidInputError(
                msg, field=f"{_OWNER}.hospital_stays", feature=_FEATURE
            )
    _validate_convalescence(episode)
    _validate_checks(episode)
    if episode.ended_on < episode.started_on:
        msg = (
            f"{_OWNER}.ended_on ({episode.ended_on}) must not precede "
            f"started_on ({episode.started_on})"
        )
        raise InvalidInputError(msg, field=f"{_OWNER}.ended_on", feature=_FEATURE)
    if episode.relapse_of == episode.episode_id:
        msg = f"{_OWNER} '{episode.episode_id}' cannot be a relapse of itself"
        raise InvalidInputError(msg, field=f"{_OWNER}.relapse_of", feature=_FEATURE)
    require_instance(
        episode.inps_base,
        (InpsSicknessBase, SpettacoloSicknessBase),
        f"{_OWNER}.inps_base",
        feature=_FEATURE,
        optional=True,
    )
    require_instance(
        episode.agricultural_days,
        AgriculturalDays,
        f"{_OWNER}.agricultural_days",
        feature=_FEATURE,
        optional=True,
    )


def _validate_checks(episode: SicknessEpisode) -> None:
    """Validate the days of the medical checks of the episode.

    Raises:
        InvalidInputError: If a day is not a date of the episode, or an earlier
            check is stated without the missed one or not before it.
    """
    missed, checked = episode.missed_check_on, episode.checked_until
    for name, day in (("missed_check_on", missed), ("checked_until", checked)):
        if day is None:
            continue
        field = f"{_OWNER}.{name}"
        require_date(day, field, feature=_FEATURE)
        if not episode.started_on <= day <= episode.ended_on:
            msg = f"{field}: {day} must be a day of the episode"
            raise InvalidInputError(msg, field=field, feature=_FEATURE)
    if checked is not None and (missed is None or checked >= missed):
        msg = f"{_OWNER}.checked_until needs a later missed_check_on"
        raise InvalidInputError(msg, field=f"{_OWNER}.checked_until", feature=_FEATURE)


def _validate_reference_wages(episode: SicknessEpisode) -> None:
    """Reject invalid contractual daily wages by reference year.

    Raises:
        InvalidInputError: If a year or its wage is invalid.
    """
    wages = episode.contractual_daily_wage_by_year
    if wages is not None and (
        not isinstance(wages, dict)
        or any(
            type(year) is not int
            or not isinstance(wage, Decimal)
            or not wage.is_finite()
            or wage < 0
            for year, wage in wages.items()
        )
    ):
        field = f"{_OWNER}.contractual_daily_wage_by_year"
        msg = f"{field}: expected years mapped to nonnegative finite Decimal wages"
        raise InvalidInputError(msg, field=field, feature=_FEATURE)


def _validate_serious(episode: SicknessEpisode) -> None:
    """Validate the documented diagnosis and treatment dates.

    Raises:
        InvalidInputError: If either fact is not valid for the episode.
    """
    require_instance(
        episode.serious_illness_kind,
        SeriousIllnessKind,
        f"{_OWNER}.serious_illness_kind",
        feature=_FEATURE,
        optional=True,
    )
    excluded = episode.excluded_comporto_days or ()
    for day in excluded:
        require_date(day, f"{_OWNER}.excluded_comporto_days", feature=_FEATURE)
        if not episode.started_on <= day <= episode.ended_on:
            msg = "SicknessEpisode.excluded_comporto_days: day outside episode"
            raise InvalidInputError(
                msg, field=f"{_OWNER}.excluded_comporto_days", feature=_FEATURE
            )
    if len(set(excluded)) != len(excluded):
        msg = "SicknessEpisode.excluded_comporto_days: duplicate day"
        raise InvalidInputError(
            msg, field=f"{_OWNER}.excluded_comporto_days", feature=_FEATURE
        )


def _validate_convalescence(episode: SicknessEpisode) -> None:
    """Validate the convalescences after the hospital stays of the episode.

    Raises:
        InvalidInputError: If a convalescence is not two ordered dates
            within the episode, starting the day after a stated stay ends.
    """
    field = f"{_OWNER}.convalescence"
    stay_ends = {last for _, last in episode.hospital_stays or ()}
    for first, last in episode.convalescence or ():
        require_date(first, field, feature=_FEATURE)
        require_date(last, field, feature=_FEATURE)
        if not episode.started_on <= first <= last <= episode.ended_on:
            msg = f"{field}: {first} - {last} must lie within the episode"
            raise InvalidInputError(msg, field=field, feature=_FEATURE)
        if first - timedelta(days=1) not in stay_ends:
            msg = f"{field}: {first} must be the day after a hospital stay ends"
            raise InvalidInputError(msg, field=field, feature=_FEATURE)
