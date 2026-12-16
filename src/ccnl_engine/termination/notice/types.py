"""The day the notice of a CCNL starts from."""

from __future__ import annotations

from enum import StrEnum

__all__ = ["NoticeStart"]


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
    """

    DAY_AFTER = "day_after"
    FIRST_OR_SIXTEENTH = "first_or_sixteenth"
    FIRST_OR_FIFTEENTH = "first_or_fifteenth"
    SAME_DAY = "same_day"
    MONDAY = "monday"
