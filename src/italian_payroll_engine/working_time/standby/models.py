"""The CCNL standby (reperibilità) rates and bands."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.standby.share.models import StandbyHourShares


class StandbyRates(BaseModel):
    """Standby pay (indennità di reperibilità) of one band of levels.

    Attributes:
        worked_day: Day of 16 hours on a working day; the hourly rate is it
            divided by :attr:`StandbyRules.hourly_divisor`.
        rest_day: Day of 24 hours on a rest day.
        holiday: Day of 24 hours on a public holiday.
        week: Week of 6 days.
        week_holiday: Week of 6 days with a public holiday.
        week_holiday_rest_day: Week of 6 days with a public holiday and a
            rest day.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    worked_day: TimeSeries
    rest_day: TimeSeries
    holiday: TimeSeries
    week: TimeSeries
    week_holiday: TimeSeries
    week_holiday_rest_day: TimeSeries


class StandbyBand(BaseModel):
    """The levels that share one set of standby rates.

    Attributes:
        levels: Level codes of the band.
        rates: Their rates.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    rates: StandbyRates


class StandbyManagers(BaseModel):
    """The managers a CCNL leaves out of the standby pay.

    Federmeccanica art. 6 (22 November 2025, p. 119): "Il personale direttivo
    è escluso dall'applicazione della presente normativa"; the declaratoria of
    level B2 (p. 66) opens with "i lavoratori direttivi" and those of B3 and A1
    build on it, while the standby table still prices "B1 e superiore".

    Attributes:
        role: Role (``Employment.roles``) of the worker left out.
        levels: Levels whose worker may hold it: there the run asks for the
            roles when they are not stated.
        identified: Whether the CCNL says that those levels are of managers.
            ``False`` when it does not (Confapi art. 28, whose table prices
            every level): the missing roles are a notice that does not block.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str = Field(min_length=1)
    levels: tuple[str, ...] = Field(min_length=1)
    identified: bool = True


class StandbyRules(BaseModel):
    """CCNL standby pay (reperibilità): rates per band, fee per call.

    Attributes:
        bands: Bands of levels with their rates; a level in none is not
            entitled.
        hourly_divisor: Hours the ``worked_day`` rate is divided by for an
            hour of standby; ``None`` where the CCNL pays by the day only.
        call_fee: Amount for each call followed by an intervention.
        call_shares: Shares of the normal hour each call is paid beside
            ``call_fee``, by the day of the event (Servizi ambientali art. 32
            h c. 6: an hour and a half at the overtime rate of a working day
            or of a holiday); ``None`` when the CCNL has none.
        in_tfr_base: Whether the standby pay enters the TFR base (art. 2120
            c. 2 c.c. lets the CCNL exclude it).
        continuous_tfr_role: Certified continuous assignment whose standby
            pay enters TFR at the levels in ``continuous_tfr_levels``.
        continuous_tfr_levels: Levels eligible for that treatment.
        turn_rate: Flat rate for a complete on-call turn, where the CCNL
            specifies turns rather than separate day and week rates.
        turn_hours: Duration of a complete turn in hours.
        minimum_turn_hours: Minimum allowed shorter turn in hours.
        minimum_turn_pay: Minimum amount for any permitted turn.
        holiday_turn_multiplier: Multiplier for a turn on a public holiday or
            scheduled weekly rest day. ``None`` leaves that event unsupported.
        short_turn_premium: Extra share paid on shorter turns pro rata.
        short_turn_premium_from: First day of a turn the premium applies
            to; ``None`` for every turn (RSA AIOP art. 58: "maggiorata del
            10%" only from the CCNL of 10 December 2026).
        night_rate: Flat amount for each night of standby spent at the
            workplace (Cooperative sociali art. 57 b: "un'indennità di 20€
            per ciascuna notte con 7 ore di reperibilità"); ``None`` when
            the CCNL has none.
        night_provenance: Source of :attr:`night_rate`.
        residential_day_rate: Flat amount for each day of occasional standby
            with the duty to reside in the facility (RSA AIOP art. 60:
            "un'indennità lorda giornaliera di euro 6,16"); ``None`` when the
            CCNL has none.
        residential_month_rate: Flat amount for each month of programmed
            standby with the duty to reside in the facility (RSA AIOP art.
            60: 79.47); ``None`` when the CCNL has none.
        residential_provenance: Source of the residential rates.
        travel_share: Share of the hour paid, without premiums, for the time
            from a call to the place and back (Federmeccanica art. 6: 85%);
            ``None`` when the CCNL has no such rule.
        managers: The managers without standby pay, if any.
        calls_provenance: Source of :attr:`travel_share` and :attr:`managers`.
        hour_shares: Shares of the normal hour that pay the standby, where
            the CCNL sets no amounts.
        provenance: Source and status of the rules.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[StandbyBand, ...] = ()
    hourly_divisor: Decimal | None = Field(default=None, gt=Decimal(0))
    call_fee: TimeSeries | None = None
    call_shares: StandbyHourShares | None = None
    in_tfr_base: bool
    continuous_tfr_role: str | None = None
    continuous_tfr_levels: tuple[str, ...] = ()
    turn_rate: TimeSeries | None = None
    turn_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    minimum_turn_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    minimum_turn_pay: Decimal | None = Field(default=None, gt=Decimal(0))
    holiday_turn_multiplier: Decimal | None = Field(default=None, ge=Decimal(1))
    short_turn_premium: Decimal = Field(default=Decimal(0), ge=Decimal(0))
    short_turn_premium_from: date | None = None
    night_rate: TimeSeries | None = None
    night_provenance: RuleProvenance | None = None
    residential_day_rate: TimeSeries | None = None
    residential_month_rate: TimeSeries | None = None
    residential_provenance: RuleProvenance | None = None
    travel_share: Decimal | None = Field(default=None, gt=0, le=1)
    managers: StandbyManagers | None = None
    calls_provenance: RuleProvenance | None = None
    hour_shares: StandbyHourShares | None = None
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def require_band_rates_without_turn_rate(self) -> Self:
        """Require the band inputs without a complete-turn rate or hour shares.

        Returns:
            The validated standby rules.

        Raises:
            ValueError: If a non-turn ruleset lacks a band, divisor or call fee.
        """
        banded = self.turn_rate is None and self.hour_shares is None
        if banded and (not self.bands or self.call_fee is None):
            msg = "standby rules without turn_rate require bands and call_fee"
            raise ValueError(msg)
        return self

    def tfr_applies(self, level_code: str, roles: frozenset[str] | None) -> bool:
        """Return whether the standby pay is part of severance remuneration.

        Returns:
            True for blanket inclusion or a qualifying continuous assignment.
        """
        return self.in_tfr_base or (
            level_code in self.continuous_tfr_levels
            and self.continuous_tfr_role in (roles or ())
        )

    def band_of(self, level_code: str) -> StandbyBand | None:
        """Return the band of a level.

        Returns:
            The band listing ``level_code``, ``None`` when none does.
        """
        return next((b for b in self.bands if level_code in b.levels), None)
