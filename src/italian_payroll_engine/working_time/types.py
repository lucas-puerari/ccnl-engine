"""Kinds of overtime, holiday work and rotating shifts."""

from enum import StrEnum


class OvertimeKind(StrEnum):
    """When overtime was worked, selecting the CCNL band of the same work kind.

    Attributes:
        WEEKDAY: Daytime overtime on a working day (straordinario diurno).
        NIGHT: Night overtime (straordinario notturno), that of the weekly
            rest day too where the festive premium is for the holidays alone
            (Turismo art. 220).
        HOLIDAY: Daytime overtime on a public holiday (straordinario festivo).
        HOLIDAY_COMPENSATORY_REST: The same overtime with a compensatory rest,
            where the CCNL pays it apart (Federmeccanica art. 7 row f: 35%,
            not 55%); without a band, as ``HOLIDAY``.  The rest must really
            be given: without it the overtime is ``HOLIDAY``.
        REST_DAY: Daytime overtime on the weekly rest day; without a rest-day
            band, as ``HOLIDAY``.  At night it is ``NIGHT_HOLIDAY`` where the
            CCNL pays the rest day like a holiday, ``NIGHT`` where not.
        SATURDAY: Overtime on Saturday where the CCNL pays it apart
            (Metalmeccanico artigianato); without a band, as ``WEEKDAY``.
        SUNDAY: Daytime overtime on a Sunday that is not the weekly rest day
            nor a holiday, where the CCNL pays it apart (Commercio art. 149:
            "le ore straordinarie di lavoro prestato nei giorni festivi o la
            domenica", 30%); without a band, as ``WEEKDAY``.  Night, rest-day
            and holiday overtime keep their own kinds.  The rest falls on
            another day: the festive overtime 'con riposo compensativo'
            (Federmeccanica art. 7 row f, 35%).  A Sunday without that rest
            is ``HOLIDAY`` or ``REST_DAY`` (row e, 55%).
        NIGHT_HOLIDAY: Night overtime on a public holiday (festivo notturno),
            and on the rest day of a CCNL that pays it like a holiday.
        NIGHT_HOLIDAY_COMPENSATORY_REST: The same night overtime with a
            compensatory rest really given (Federmeccanica row m); without a
            band, as ``NIGHT_HOLIDAY``.
        NIGHT_SUNDAY: Night overtime on a Sunday that is not a holiday, where
            the CCNL pays it apart (Energia art. 28: "Notturno domenicale
            1,75"); without a band, as ``NIGHT``.  The rest falls on another
            day (Federmeccanica row m); without it, ``NIGHT_HOLIDAY`` (row l).
        SUPPLEMENTARY: Part-time hours beyond the agreed ones within the full
            week (D.Lgs. 81/2015 art. 6 c. 2), at the supplementare band.
        SUPPLEMENTARY_NIGHT: Part-time supplementary hours at night where the
            CCNL pays them apart; without their own band, as SUPPLEMENTARY.
        ELASTIC_PLACEMENT: Part-time hours moved to another time under an
            elastic clause (D.Lgs. 81/2015 art. 6 c. 4): already in the pay,
            they take the premium of their band only.
        ELASTIC_PLACEMENT_SHORT_NOTICE: The same hours moved on a notice
            shorter than the CCNL's, where it pays them apart (Terme art. 20
            V: 3% in place of 1.5% under four days).
        ELASTIC_INCREASE: Part-time hours added under an elastic clause,
            paid with the premium of their band.
        ELASTIC_INCREASE_SHORT_NOTICE: The same hours added on a notice
            shorter than the CCNL's (Terme art. 20 VIII: 30%, not 25%).
        MULTIWEEK: Hours above the normal week of a multi-week schedule
            (orario plurisettimanale), Monday to Friday: already in the pay
            of the normal week, they take the premium of their band only.
        MULTIWEEK_SATURDAY: The same hours on a Saturday.
        MULTIWEEK_SUDDEN: Hours of a multi-week schedule for sudden needs,
            Monday to Friday, premium only.
        MULTIWEEK_SUDDEN_SATURDAY: The same hours on a Saturday.
        MOVED_HOURS: Hours of a full-time worker that the employer moves out of
            the ordinary timetable (Telecomunicazioni art. 26 c. 2: "ore di
            lavoro non coincidenti con la collocazione ordinaria", 15%):
            already in the pay, they take the premium of their band only.
        RECOVERY_COURSE: Hours of a teacher's recovery course beyond the
            orario d'obbligo (scuola, Tabella E1.6), paid at their band.
        EXTRA_TEACHING: Additional teaching hours of a teacher.
        EXTRA_NON_TEACHING: Additional non-teaching hours of a teacher.
        UNION_MEETING: Paid hours of a union meeting outside the working hours
            (Autoscuole art. 39 c. 1): no work, so no overtime to count; the
            caller states those the clause owes.
        TRAINING: Hours of training outside the normal hours, which the CCNL
            pays at the plain hour (Logistica art. 13 c. 13: "esclusivamente la
            retribuzione oraria ordinaria"); no overtime to count.
        DAILY_REST_LATE_RECOVERY: Hours of missed daily rest recovered after
            the contractual deadline; the ordinary wage already paid covers
            the hours, so only the contractual indemnity is due.
    """

    WEEKDAY = "weekday"
    NIGHT = "night"
    HOLIDAY = "holiday"
    HOLIDAY_COMPENSATORY_REST = "holiday_compensatory_rest"
    REST_DAY = "rest_day"
    NIGHT_HOLIDAY = "night_holiday"
    NIGHT_HOLIDAY_COMPENSATORY_REST = "night_holiday_compensatory_rest"
    NIGHT_SUNDAY = "night_sunday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"
    SUPPLEMENTARY = "supplementare"
    SUPPLEMENTARY_NIGHT = "supplementare_notturno"
    ELASTIC_PLACEMENT = "elastica_collocazione"
    ELASTIC_PLACEMENT_SHORT_NOTICE = "elastica_collocazione_breve_preavviso"
    ELASTIC_INCREASE = "elastica_aumento"
    ELASTIC_INCREASE_SHORT_NOTICE = "elastica_aumento_breve_preavviso"
    MULTIWEEK = "plurisettimanale"
    MULTIWEEK_SATURDAY = "plurisettimanale_sabato"
    MULTIWEEK_SUDDEN = "plurisettimanale_improvviso"
    MULTIWEEK_SUDDEN_SATURDAY = "plurisettimanale_improvviso_sabato"
    MOVED_HOURS = "ore_spostate"
    RECOVERY_COURSE = "corso_recupero"
    EXTRA_TEACHING = "insegnamento_aggiuntivo"
    EXTRA_NON_TEACHING = "non_insegnamento_aggiuntivo"
    UNION_MEETING = "assemblea"
    TRAINING = "formazione"
    DAILY_REST_LATE_RECOVERY = "recupero_riposo_giornaliero_tardivo"


#: Hours already in the pay, which take the premium of their band only.
PREMIUM_ONLY = frozenset({
    OvertimeKind.DAILY_REST_LATE_RECOVERY,
    OvertimeKind.ELASTIC_PLACEMENT,
    OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE,
    OvertimeKind.MULTIWEEK,
    OvertimeKind.MULTIWEEK_SATURDAY,
    OvertimeKind.MULTIWEEK_SUDDEN,
    OvertimeKind.MULTIWEEK_SUDDEN_SATURDAY,
    OvertimeKind.MOVED_HOURS,
})


class HolidayWorkKind(StrEnum):
    """Which holiday or rest-day work a :class:`HolidayWorkEvent` pays.

    Attributes:
        HOLIDAY: Hours worked on a public holiday (festività).
        HOLIDAY_COMPENSATORY_REST: Hours worked on a public holiday or rest
            day for which the worker takes a compensatory rest day.
        SUNDAY: Ordinary hours worked on a Sunday by a worker whose weekly
            rest falls on another day.
        REST_DAY: Hours worked on the weekly rest day.
        NIGHT_HOLIDAY: Hours worked on a public holiday at night (lavoro
            festivo notturno), which a CCNL may pay at a rate of its own.
        NIGHT_HOLIDAY_COMPENSATORY_REST: The same hours with a compensatory
            rest day (metalmeccanici: notturno festivo con riposo
            compensativo).
        NIGHT_HOLIDAY_SHIFT: Night hours on a public holiday of a rotating
            shift worker, from 22:00 to 6:00, where the CCNL pays them apart
            (Federmeccanica art. 7 row h, shift column); hours before 22:00
            are ``NIGHT_HOLIDAY``.
        NIGHT_HOLIDAY_SHIFT_COMPENSATORY_REST: The same shift hours with a
            compensatory rest day (row i, shift column); a Sunday night with
            the rest on another day is this one, not a night shift event.
        SATURDAY_SIXTH_DAY: Ordinary hours worked on Saturday or the sixth
            day of the week (Alimentari art. 31).
        NIGHT_SUNDAY: Ordinary hours worked on a Sunday at night, where the
            CCNL pays them at a rate of its own (Vigilanza ASSIV, servizi
            fiduciari, art. 11: lavoro domenicale notturno); the Sunday
            hours before 22:00 are ``SUNDAY``.
    """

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


class ShiftKind(StrEnum):
    """Rotating shift a :class:`ShiftWorkEvent` pays.

    Attributes:
        DAY: A day shift of a rotation (turno diurno).
        NIGHT: A night shift of a rotation (turno notturno).
    """

    DAY = "day"
    NIGHT = "night"
