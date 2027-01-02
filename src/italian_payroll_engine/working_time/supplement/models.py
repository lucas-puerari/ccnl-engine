"""The CCNL supplement bands of night, holiday and shift work and the hourly base."""

from __future__ import annotations

from decimal import Decimal
from enum import StrEnum
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.supplement.overtime.models import OvertimeHours
from italian_payroll_engine.working_time.tfr.models import SupplementTfr

#: Work on a public holiday the worker is not given another day of rest for.
PUBLIC_HOLIDAY_WORK = frozenset({"holiday", "night_holiday", "night_holiday_shift"})


class HourlyBaseMethod(StrEnum):
    """Monthly pay elements the CCNL divides by its hourly divisor.

    The individual elements of the worker (superminimi, aumenti di merito,
    assegni ad personam) enter it as :class:`IndividualElementsRule` says.

    Attributes:
        MINIMO_TABELLARE: The base salary of the level only.
        MINIMO_E_CONTINGENZA: The base salary and the fixed contingenza allowance,
            without seniority or other allowances.
        MINIMO_E_SECONDO_LIVELLO: The base salary and the elements of a
            territorial or company agreement (Cooperative agricole art. 60).
        MINIMO_E_ANZIANITA: The base salary and the seniority increments,
            no allowance (CCNL chimica art. 15 punto 1 leaves the EDR out).
        MINIMO_ANZIANITA_E_CONTINGENZA: The base salary, the seniority
            increments and the contingenza (Terme art. 24 c. XII lists them
            for its maggiorazioni and not the EDR).
        GROSS_INCL_ALLOWANCES: The base salary, the seniority increments
            and every fixed allowance paid in cash.
    """

    MINIMO_TABELLARE = "minimo_tabellare"
    MINIMO_E_CONTINGENZA = "minimo_e_contingenza"
    MINIMO_E_SECONDO_LIVELLO = "minimo_e_secondo_livello"
    MINIMO_E_ANZIANITA = "minimo_e_anzianita"
    MINIMO_ANZIANITA_E_CONTINGENZA = "minimo_anzianita_e_contingenza"
    GROSS_INCL_ALLOWANCES = "gross_incl_allowances"


class IndividualInBase(StrEnum):
    """Where the individual elements of the worker enter the hourly base.

    Attributes:
        INCLUDED: In the hourly rate of the hour and of every supplement
            (Federmeccanica Sez. Quarta Titolo IV art. 3: "gli aumenti di
            merito nonché gli altri compensi eventualmente fissati a mese").
        EXCLUDED: In neither (the CCNL lists only collective elements).
        HOUR_ONLY: In the rate of the hour, not in the base of its
            maggiorazione (Commercio art. 149: the hour at the retribuzione
            di fatto of art. 208, the maggiorazione on the normale
            retribuzione of art. 206).
    """

    INCLUDED = "included"
    EXCLUDED = "excluded"
    HOUR_ONLY = "hour_only"


class IndividualElementsRule(BaseModel):
    """The CCNL rule on the individual elements in the hourly base.

    Attributes:
        in_hourly_base: Where the elements enter.
        codes: The only elements the hourly base of the CCNL holds, by the code
            the caller states; ``None`` for all.  A base with elements of its
            own, such as the whole pay of an unpaid absence, holds every one.
        provenance: Source of the rule; the engine reads it only when
            ``verified``, or ``derived`` from a clause that does not settle it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    in_hourly_base: IndividualInBase
    codes: tuple[str, ...] | None = Field(default=None, min_length=1)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _codes(self) -> Self:
        if self.codes and self.in_hourly_base is IndividualInBase.EXCLUDED:
            msg = "codes name elements in the hourly base, which holds none"
            raise ValueError(msg)
        return self


class SupplementWork(StrEnum):
    """Ordinary work a CCNL pays a supplement on, apart from overtime.

    Attributes:
        NIGHT: Ordinary hours worked at night.
        NIGHT_EARLY: Ordinary night hours before 22:00, where a CCNL starts
            the night earlier and pays them less (Confapi art. 29 row b).
        HOLIDAY: Hours worked on a public holiday (festività).
        HOLIDAY_COMPENSATORY_REST: Hours worked on a public holiday or rest
            day with a compensatory rest day (metalmeccanici: festivo con
            riposo compensativo).
        SUNDAY: Ordinary hours worked on a Sunday by a worker whose weekly
            rest falls on another day.
        REST_DAY: Hours worked on the weekly rest day.
        NIGHT_HOLIDAY: Hours worked on a public holiday at night.
        NIGHT_HOLIDAY_COMPENSATORY_REST: The same with a compensatory rest.
        NIGHT_HOLIDAY_SHIFT: Night hours on a public holiday of a rotating
            shift worker, from 22:00 to 6:00.
        NIGHT_HOLIDAY_SHIFT_COMPENSATORY_REST: The same with a compensatory
            rest.
        SATURDAY_SIXTH_DAY: Ordinary hours worked on Saturday or the sixth day.
        NIGHT_SUNDAY: Ordinary hours worked on a Sunday at night.
        DAY_SHIFT: Hours of a rotating day shift.
        NIGHT_SHIFT: Hours of a rotating night shift.
    """

    NIGHT = "night"
    NIGHT_EARLY = "night_early"
    HOLIDAY = "holiday"
    HOLIDAY_COMPENSATORY_REST = "holiday_compensatory_rest"
    SUNDAY = "sunday"
    REST_DAY = "rest_day"
    NIGHT_HOLIDAY = "night_holiday"
    NIGHT_HOLIDAY_COMPENSATORY_REST = "night_holiday_compensatory_rest"
    NIGHT_HOLIDAY_SHIFT = "night_holiday_shift"
    NIGHT_HOLIDAY_SHIFT_COMPENSATORY_REST = "night_holiday_shift_compensatory_rest"
    SATURDAY_SIXTH_DAY = "saturday_sixth_day"
    NIGHT_SUNDAY = "night_sunday"
    DAY_SHIFT = "day_shift"
    NIGHT_SHIFT = "night_shift"


class SupplementBand(BaseModel):
    """CCNL supplement on ordinary night, holiday, Sunday or shift hours.

    ``rate * hours * hourly base``: the maggiorazione only, for the substitute tax.

    Attributes:
        code: Identifier of the band, unique in the CCNL.
        description: What the band pays.
        work: The work it pays.
        rate: Share of the hourly base, or an amount if ``fixed_per_hour``.
        fixed_per_hour: Whether the rate is an absolute EUR amount per hour.
        per_shift: Whether the rate is an EUR amount per turn of the event.
        maximum_shift_hours: Maximum hours of one eligible turn, if specified.
        hours_limit_provenance: Signed source of that limit.
        half_day_hours: With ``shift_divisor``, the hours of half a day: an event is
            one turn, half when shorter (Chimica art. 21 c. 9: "1/50 o [...] 1/25").
        whole_shift_hours: Hours of a whole turn of a band ``per_shift``: an event
            that states fewer is paid in proportion, one that states none is whole
            (Area Sanità 2019-2021 art. 29 c. 6: a daytime guard of 12 hours).
        minimum_shift_hours: Hours under which such a turn is not paid (six there).
        shift_divisor: With ``per_shift``, the rate is a share of the monthly
            base salary of the level, paid for each turn over this divisor
            (Igiene ambientale art. 32 lett. g: 1/22), ``None`` for an amount;
            without it, the hourly divisor of the band, ``None`` for that of the
            CCNL (Comunicazione artigianato art. 60: 156 on the third shift).
        per_day: Whether the rate is a share of the daily quota of the
            monthly pay elements of :attr:`base`, paid once for the day of
            the event whatever its hours: the elements over the daily divisor of the
            absence rule (Vigilanza ASSIV servizi fiduciari arts. 10 and 14).
        day_minimum: Whether the share of the day is the least a call pays:
            the hours of the event, paid as overtime by their own event, are
            taken off it (Logistica art. 76 c. 5).
        base: Monthly pay elements of its hourly base when the CCNL names
            others than :attr:`TimeSupplements.hourly_base_method` (Pubblici
            Esercizi art. 130); ``None`` for the hourly base of the CCNL.
        base_of_premium: Whether :attr:`base` is that of the maggiorazione
            alone, the hours paid apart keeping the hourly pay of the CCNL
            (Pulizia artigianato art. 20: the 20% on the "tabellare").
        base_excluded: Allowances its hourly base leaves out, in place of
            :attr:`TimeSupplements.hourly_base_excluded`, when the CCNL lists
            other elements for it (Edilizia ANCE art. 43: the Saturday 8% on
            the elements 1-5, 7 and 8 of art. 44, art. 54 on 1-5, 8 and 9);
            ``None`` for those of the CCNL.
        individual_codes: Individual pay element codes that enter this base in
            place of the general individual-pay rule (AGIDAE art. 52.1).
        hours_paid_apart: ``True`` when the CCNL also pays the hours
            themselves on top of the monthly pay ("oltre alla normale
            retribuzione, quella per le ore"), ``False`` when the monthly pay
            covers them, ``None`` when the text does not settle it.  The
            engine posts the supplement only; the hours paid apart are
            ordinary pay it does not post.
        service: Code of the kind of service the band pays, stated on each
            event (``NightShiftEvent.service``, ``ShiftWorkEvent.service``),
            when the CCNL pays the same
            work at different rates by the service (Farmacie art. 19: doors
            open or closed, the first 8 hours or beyond); ``None`` otherwise.
        role: Role code the band is reserved to (``Employment.roles``);
            ``None`` for who holds no role of the other bands of the work.
        levels: Level codes the band is reserved to; empty for every level.
        subsectors: Sub-sectors (``EmployerProfile.subsector``) the band is
            reserved to, as an overtime band (Alimentari art. 31 tables).
        max_hours: Maximum ordinary hours in one event eligible for this band;
            excess hours need their own classification by the caller.
        categories: Worker categories the band is reserved to.
        excludes_periodic_shift: Whether this band excludes rotating-shift hours.
        periodic_shift_rate: Rate of the rotating-shift hours the band
            excludes (Edilizia ANCE art. 54); ``None`` pays them nothing.
        sunday_rate: Rate of an event of a Sunday (Chimica art. 3 D 17).
        ordinary_sunday_rate: Rate on a non-holiday Sunday when the weekly
            rest is on another day (Asstel arts. 29-30).
        holiday_rate: Rate of an event of a national holiday, or of the patron
            saint day of the employer, on another weekday (Funzioni locali art.
            25 c. 5 d: "turno festivo infrasettimanale [...] 100%").
        eve_rate: Rate of an event of the day before a Sunday or a holiday: a
            night that starts then ends on it (Funzioni locali art. 25 c. 3 e:
            "tra le ore 22 del giorno prefestivo e le ore 6 del giorno festivo").
        premium_on_actual_pay: Whether the maggiorazione is on the
            retribuzione di fatto, the individual elements included, where the
            CCNL keeps them out of the other premiums (DMO art. 134).
        on_overtime_hour: Whether the base is that of the overtime hour, with
            ``hourly_base_yearly_payments`` (Anas art. 102 c. 1: a holiday hour
            on "la retribuzione oraria di cui all'art. 99, comma 2").
        no_premium_days: Days (``MM-DD``) whose hours are paid without the
            maggiorazione (Turismo art. 128 c. 2: 4 November).
        added: Whether the band is paid on top of the band of the same work
            the event takes, chosen apart from it (Gomma Plastica art. 12 c.
            5: a fixed amount by level for each night shift besides the 28%);
            ``False`` for the band of the work.
        overtime: The overtime hours the added amount is paid on too.
        sunday_apart: Whether the same night hours have a row of their own
            on a Sunday, as festive night work: an ordinary night event on a
            Sunday is then paid with a notice naming the right one.
        tfr: Whether its pay enters the TFR base, in place of what
            :class:`~italian_payroll_engine.working_time.tfr.models.SupplementTfrRule`
            says of the premiums; ``None`` takes the rule.
        ordinary_tax: Whether its pay is taxed as ordinary pay: an allowance
            counted in turns that is no pay of a shift, a night or a holiday
            (Logistica art. 9 c. 15), out of the work-time substitute tax.
        weekdays: Eligible ISO weekdays, or empty for any day.
        exclusive_with: Other supplement band codes a claim for this band
            must not be combined with on the same day.
        provenance: Source of the band.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    work: SupplementWork
    rate: TimeSeries
    fixed_per_hour: bool = False
    per_shift: bool = False
    maximum_shift_hours: Decimal | None = Field(default=None, gt=0)
    hours_limit_provenance: RuleProvenance | None = None
    shift_divisor: int | None = Field(default=None, ge=1)
    half_day_hours: Decimal | None = Field(default=None, gt=0)
    whole_shift_hours: Decimal | None = Field(default=None, gt=0)
    minimum_shift_hours: Decimal | None = Field(default=None, gt=0)
    per_day: bool = False
    day_minimum: bool = False
    base: HourlyBaseMethod | None = None
    individual_codes: tuple[str, ...] | None = None
    base_of_premium: bool = False
    base_excluded: tuple[str, ...] | None = None
    hours_paid_apart: bool | None
    service: str | None = Field(default=None, pattern=r"^[a-z][a-z0-9_]*$")
    role: str | None = None
    levels: tuple[str, ...] = ()
    subsectors: tuple[str, ...] = ()
    max_hours: Decimal | None = Field(default=None, gt=0)
    categories: tuple[WorkerCategory, ...] = ()
    excludes_periodic_shift: bool = False
    periodic_shift_rate: Decimal | None = Field(default=None, ge=0, le=1)
    sunday_rate: Decimal | None = Field(default=None, ge=0, le=2)
    ordinary_sunday_rate: Decimal | None = Field(default=None, ge=0, le=2)
    holiday_rate: Decimal | None = Field(default=None, ge=0, le=2)
    eve_rate: Decimal | None = Field(default=None, ge=0, le=2)
    no_premium_days: tuple[str, ...] = ()
    added: bool = False
    overtime: OvertimeHours | None = None
    sunday_apart: bool = False
    premium_on_actual_pay: bool = False
    on_overtime_hour: bool = False
    tfr: SupplementTfr | None = None
    ordinary_tax: bool = False
    weekdays: frozenset[Literal[1, 2, 3, 4, 5, 6, 7]] = frozenset()
    exclusive_with: frozenset[str] = frozenset()
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_unit(self) -> Self:
        """Reject a band paid both per hour and per turn.

        Returns:
            The validated band.

        Raises:
            ValueError: When two of them are set, or one without the other it
                needs.
        """
        amount = self.fixed_per_hour or self.per_shift
        rules = (
            (
                self.per_day and (amount or self.added),
                "paid per day is a share of the day",
            ),
            (self.day_minimum and not self.per_day, "has a day_minimum but no per_day"),
            (
                self.base_of_premium and not self.hours_paid_apart,
                "pays no hour of its own",
            ),
            (
                self.fixed_per_hour and self.per_shift,
                "is paid per hour or per turn, not both",
            ),
            (
                self.shift_divisor is not None and self.fixed_per_hour,
                "has a divisor for a fixed amount",
            ),
            (
                self.half_day_hours and not (self.per_shift and self.shift_divisor),
                "has half a day of no paid day",
            ),
            (self.added and not amount, "is added and no fixed amount"),
            (
                self.overtime and not (self.added and self.fixed_per_hour),
                "is paid on overtime and is no added amount per hour",
            ),
        )
        for broken, why in rules:
            if broken:
                msg = f"supplement band {self.code} {why}"
                raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _turn_hours(self) -> Self:
        """Reject the hours of a turn on a band that pays no whole turn.

        Returns:
            The validated band.

        Raises:
            ValueError: When the band is not paid by the turn, or its minimum
                turn is not shorter than the whole one.
        """
        whole, least = self.whole_shift_hours, self.minimum_shift_hours
        if whole and (not self.per_shift or self.half_day_hours is not None):
            msg = (
                f"supplement band {self.code} has the hours of a whole turn and is "
                "not paid by the turn"
            )
            raise ValueError(msg)
        if least and least >= (whole or 0):
            msg = (
                f"supplement band {self.code} has a minimum turn that is not "
                "shorter than the whole one"
            )
            raise ValueError(msg)
        return self

    @property
    def paid_apart(self) -> bool | None:
        """Whether the hours themselves are due on top of the monthly pay.

        Returns:
            The CCNL's ``hours_paid_apart``; where it is silent, the law for
            the hours worked on a public holiday (L. 260/1949 art. 5 c. 3:
            "oltre la normale retribuzione globale di fatto giornaliera, [...]
            la retribuzione per le ore di lavoro effettivamente prestate");
            ``None`` for other work the CCNL does not settle.
        """
        if self.hours_paid_apart is not None:
            return self.hours_paid_apart
        return True if self.work in PUBLIC_HOLIDAY_WORK else None
