"""Buckets of paid leave and the unit each one is counted in."""

from __future__ import annotations

from enum import StrEnum

__all__ = ["HALF_MONTH_DAYS", "LeaveBucket", "MonthCredit"]


class LeaveBucket(StrEnum):
    """A bucket of paid leave a CCNL grants every year.

    Attributes:
        FERIE: Annual leave (ferie, art. 2109 c.c. and D.Lgs. 66/2003 art.
            10), counted in working days.
        ROL: Paid hours of the reduction of the working time (riduzione
            dell'orario di lavoro, permessi annui retribuiti), counted in
            hours.  A CCNL that pools the hours of the abolished festivities
            with them (the PAR of the metalmeccanici, the 104 hours of the
            Turismo) keeps the pool here.
        EX_FESTIVITA: Paid hours in place of the festivities abolished by
            L. 54/1977, counted in hours, when the CCNL keeps them apart
            from the ROL.
        FLESSIBILITA: Paid hours a flexible working time adds (Studi
            professionali art. 92), counted in hours, keyed by the year the
            yearly programme of flexibility starts.
        BANCA_ORE: Overtime hours the worker banked to rest them, counted in
            hours, when the CCNL gives them an account and a deadline of
            their own (Autoscuole art. 16 cc. 8 and 14).
        WORKING_TIME_REDUCTION: Banked reductions of working time, not
            overtime: rested, and paid at the end of the employment only
            where the CCNL says so.
    """

    FERIE = "ferie"
    ROL = "rol"
    EX_FESTIVITA = "ex_festivita"
    FLESSIBILITA = "flessibilita"
    GIORNATE_PERMESSO = "giornate_permesso"
    PATRONO = "patrono"
    BANCA_ORE = "banca_ore"
    WORKING_TIME_REDUCTION = "working_time_reduction"

    @property
    def unit(self) -> str:
        """Unit the bucket is counted in: ``"days"`` or ``"hours"``."""
        by_day = {LeaveBucket.FERIE, LeaveBucket.GIORNATE_PERMESSO}
        return "days" if self in by_day else "hours"


#: Days of a month above which a month fraction counts as a whole month.
HALF_MONTH_DAYS = 15


class MonthCredit(StrEnum):
    """Which months of service accrue a twelfth of the year.

    Attributes:
        WHOLE_MONTH: Only a month served every day ("per ogni mese intero
            di servizio prestato").
        MORE_THAN_HALF: A month served more than fifteen days counts as a
            whole month, a shorter one accrues nothing ("la frazione di mese
            superiore ai 15 giorni viene considerata come mese intero").
        HALF_OR_MORE: A month served fifteen days or more counts as a whole
            month (lavoro domestico: "le frazioni di mese, quando
            raggiungono o superano i 15 giorni").
        TWO_WEEKS: A fraction of at least fourteen calendar days accrues a
            whole month (SMI art. 92: "non inferiore a due settimane").
        CUMULATED: The days of the fractions of month of the year are summed:
            one twelfth for every thirty, and one for a residue of fifteen or
            more (FIPE art. 114 c. 13 and art. 135 c. 9: "le frazioni di mese
            saranno cumulate"); the balance keeps the days summed.
        TWENTY_SIXTHS: A month fraction accrues the share of a twelfth its
            working days served make in twenty-sixths, six a week (Turismo
            art. 225: "i giorni lavorati - determinati in ventiseiesimi -
            ... daranno diritto alla maturazione di un ugual numero di
            ventiseiesimi di un rateo di ... ferie e permessi").
        TWENTY_SIXTHS_OR_CUMULATED: A month fraction accrues the higher of
            its twenty-sixths and of the rateos its days newly reach when
            cumulated: a seasonal fixed term extended by the rest of its
            overtime (Pubblici Esercizi art. 127 c. 3), never below the
            CCNL's own count; the balance keeps the days summed.
        CALENDAR_DAYS: A month fraction accrues the share of a twelfth its
            days served make of the days of the month (Metalmeccanica
            industria art. 5: "in ragione di anno di servizio ed in misura
            proporzionalmente ridotta per le frazioni di esso").
        WEEKDAYS_SHARE: A month fraction accrues the share of a twelfth its
            days served from Monday to Friday make of those of the month, the
            hours of a week spread on five days (Logistica, cooperative section
            art. 61: "per ogni ora comunque giustificata").
    """

    WHOLE_MONTH = "whole_month"
    MORE_THAN_HALF = "more_than_half"
    HALF_OR_MORE = "half_or_more"
    TWO_WEEKS = "two_weeks"
    CUMULATED = "cumulated"
    TWENTY_SIXTHS = "twenty_sixths"
    TWENTY_SIXTHS_OR_CUMULATED = "twenty_sixths_or_cumulated"
    CALENDAR_DAYS = "calendar_days"
    WEEKDAYS_SHARE = "weekdays_share"

    def credits(self, served_days: int, month_days: int) -> bool:
        """Return whether a month served ``served_days`` days accrues.

        Returns:
            ``True`` when the month accrues a twelfth of the year.
        """
        if self is MonthCredit.WHOLE_MONTH:
            return served_days >= month_days
        if self is MonthCredit.HALF_OR_MORE:
            return served_days >= HALF_MONTH_DAYS
        if self is MonthCredit.TWO_WEEKS:
            return served_days >= 14
        if self in _BY_SHARE:
            return False
        return served_days > HALF_MONTH_DAYS


#: The month rules that credit a share of a twelfth, not a whole one.
_BY_SHARE = frozenset({
    MonthCredit.CUMULATED,
    MonthCredit.TWENTY_SIXTHS,
    MonthCredit.TWENTY_SIXTHS_OR_CUMULATED,
    MonthCredit.CALENDAR_DAYS,
    MonthCredit.WEEKDAYS_SHARE,
})
