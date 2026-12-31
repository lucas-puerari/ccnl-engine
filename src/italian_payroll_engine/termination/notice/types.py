"""The day the notice of a CCNL starts from."""

from __future__ import annotations

from enum import StrEnum

__all__ = ["NoticeAbsence", "NoticeStart"]


class NoticeStart(StrEnum):
    """The day the notice of a CCNL starts from.

    Attributes:
        DAY_AFTER: The day after the act is received.
        FIRST_OR_SIXTEENTH: The first 1st or 16th of a month after the act
            is received.
        FIRST_OR_FIFTEENTH: The first 1st or 15th of a month after the act
            is received (Grafica editoria Parte III art. 13: "I termini di
            disdetta decorrono dal 1° o dal 15° di ciascun mese").
        SAME_DAY: The day the act is received (OOSS: "decorre dal giorno
            in cui viene comunicata la volontà di recesso").
        MONDAY: The first Monday after the act is received (Agenzie
            marittime art. 40: "per il personale con mansioni non
            impiegatizie dal lunedì").
        NEXT_WORKING_WEEK: The first scheduled weekday of the next week;
            waiting days before it are not notice days.
        FIRST_OR_SIXTEENTH_WITH_GAP: The day after the act is received; the
            months and days of the band run from the first 1st or 16th of a
            month after it, the days before it adding to the notice (ANIEM
            art. 71: "considerandosi come maggior termine di preavviso i
            giorni eventualmente intercorrenti tra la effettiva
            comunicazione e la metà o la fine del mese").
        FIFTEENTH_OR_MONTH_END: The first 15th or last day of a month after
            receipt. The days before that boundary are not notice days.
        FIFTEENTH_OR_MONTH_END_WITH_GAP: The day after the act is received;
            the band runs from that day if it is the 15th or the last of a
            month, else from the next of them, the days before it adding to
            the notice (Energia e petrolio art. 50: "se la data di
            decorrenza è diversa dal 15 o dal 30 (o 28 o 31) del mese, i
            periodi [...] si considerano aumentati di un numero di giorni
            pari quelli mancanti al 15 o al 30").
    """

    DAY_AFTER = "day_after"
    FIRST_OR_SIXTEENTH = "first_or_sixteenth"
    FIRST_OR_FIFTEENTH = "first_or_fifteenth"
    SAME_DAY = "same_day"
    MONDAY = "monday"
    NEXT_WORKING_WEEK = "next_working_week"
    FIRST_OR_SIXTEENTH_WITH_GAP = "first_or_sixteenth_with_gap"
    FIFTEENTH_OR_MONTH_END = "fifteenth_or_month_end"
    FIFTEENTH_OR_MONTH_END_WITH_GAP = "fifteenth_or_month_end_with_gap"


class NoticeAbsence(StrEnum):
    """An absence that suspends the notice by the CCNL.

    Attributes:
        SICKNESS: A documented sickness, and a non-work injury the
            sickness rules cover (AGIDAE art. 87 c. 2: "La sopravvenuta
            malattia interrompe il preavviso").
        INJURY: A work injury (Orafi: "L'infortunio sul lavoro sospende il
            decorso del preavviso nel caso di licenziamento").
        FERIE: The ferie taken, of the closed runs and of the run.
        UNPAID: An unpaid absence of the run (``AbsenceEvent``); those of
            the closed runs are not kept.  With the ferie they make the
            "giornate di mancata prestazione" of Confimi art. 68.
    """

    SICKNESS = "sickness"
    INJURY = "injury"
    FERIE = "ferie"
    UNPAID = "unpaid"
