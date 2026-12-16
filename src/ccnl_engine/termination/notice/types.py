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
        FIRST_OR_SIXTEENTH_WITH_GAP: The day after the act is received; the
            months and days of the band run from the first 1st or 16th of a
            month after it, the days before it adding to the notice (ANIEM
            art. 71: "considerandosi come maggior termine di preavviso i
            giorni eventualmente intercorrenti tra la effettiva
            comunicazione e la metà o la fine del mese").
    """

    DAY_AFTER = "day_after"
    FIRST_OR_SIXTEENTH = "first_or_sixteenth"
    FIRST_OR_FIFTEENTH = "first_or_fifteenth"
    SAME_DAY = "same_day"
    MONDAY = "monday"
    FIRST_OR_SIXTEENTH_WITH_GAP = "first_or_sixteenth_with_gap"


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
