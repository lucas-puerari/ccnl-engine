"""The parts of an INPS indemnity a CCNL sets against its top-up."""

from __future__ import annotations

from enum import StrEnum

__all__ = ["CountedIndemnity"]


class CountedIndemnity(StrEnum):
    """Which part of the INPS indemnity the employer's share is reduced by.

    Attributes:
        WHOLE: All of it.
        NORMAL_PAY: The part of the minimum, the seniority and the individual
            increases (Logistica art. 63 A c. 14).
        MONTHLY_PAY_AND_RATEI: The part of the whole monthly pay, and the
            part of the ratei of the extra months at its own amount: the
            CCNL grosses up the first alone and withholds the second when it
            pays those months (Autoscuole art. 23 D cc. 3 and 5).
    """

    WHOLE = "whole"
    NORMAL_PAY = "normal_pay"
    MONTHLY_PAY_AND_RATEI = "monthly_pay_and_ratei"
