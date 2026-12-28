"""Who pays the days a suspension takes off the pay of a month."""

from __future__ import annotations

from enum import StrEnum

__all__ = ["DayCover"]


class DayCover(StrEnum):
    """Who pays the days a sickness or an insured leave takes in the month.

    Attributes:
        INSURER: INPS or INAIL pays a benefit for some of them, to the worker
            or through the employer.
        EMPLOYER: No benefit is paid and the employer pays each of them, in
            full or in part.
        NOBODY: No benefit is paid and some of them are without any pay.
    """

    INSURER = "insurer"
    EMPLOYER = "employer"
    NOBODY = "nobody"
