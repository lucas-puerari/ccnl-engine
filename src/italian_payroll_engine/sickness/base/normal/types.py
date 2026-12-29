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
        MONTHLY_PAY: The part of the whole monthly pay.  That of the ratei
            of the extra months is recorded and withheld by the run that
            pays them (Autoscuole art. 23 D cc. 3 and 5;
            :mod:`italian_payroll_engine.extra_month.insurer.services`).
    """

    WHOLE = "whole"
    NORMAL_PAY = "normal_pay"
    MONTHLY_PAY = "monthly_pay"
