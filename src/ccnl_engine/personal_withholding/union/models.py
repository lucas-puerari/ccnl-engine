"""The union dues a CCNL has the employer withhold on a signed delegation.

The CCNL sets a share of the worker's pay table, on the delegation the
worker signs: FIPE art. 53 and Turismo art. 47, "non [...] inferiore all'1%
della paga base e contingenza in atto al primo gennaio di ciascun anno e
per 14 mensilità"; Sanità privata AIOP-ARIS art. 80, "l'1% della paga base
e contingenza per 12 mensilità"; Gas acqua art. 8, "l'1% sui minimi
tabellari integrati".  The bundle base salary is the paga base with the
contingenza (the minimi tabellari integrati in Gas acqua).  Where the
contingenza is a fixed allowance of its own (Multiservizi art. 61, "l'1%
della retribuzione tabellare e indennità di contingenza per 14
mensilità"), the rule names it among the allowances of the base.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict

from ccnl_engine.agreement.validity.rules import TimeSeries

__all__ = ["UnionDues", "UnionDuesReference"]


class UnionDuesReference(StrEnum):
    """The date the base salary of the dues is read on.

    Attributes:
        MONTH: The competence date of the run.
        JANUARY: 1 January of the year of the run ("in atto al primo
            gennaio di ciascun anno").
    """

    MONTH = "month"
    JANUARY = "january"


class UnionDues(BaseModel):
    """The share of the base salary the employer withholds as union dues.

    Attributes:
        rate: Share of the base salary, a series by date (``0.01``); the
            least where the CCNL lets the union set more.
        reference: The date the base salary is read on.
        payments: The yearly payments that bear the dues: 12, the monthly
            payslips; 13 and 14 add the tredicesima and the quattordicesima
            the runs pay.
        allowances: Codes of the fixed allowances the base also counts, at
            the amount the run pays them (a frozen contingenza has one
            value at every date).
        whole_pay: Whether the base is the whole monthly pay, the seniority
            and the individual elements included (Terme art. 69 V: "non potrà
            essere inferiore all'1% della retribuzione globale di fatto"), in
            place of the base salary; ``allowances`` is then empty.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: TimeSeries
    reference: UnionDuesReference = UnionDuesReference.MONTH
    payments: Literal[12, 13, 14] = 12
    allowances: tuple[str, ...] = ()
    whole_pay: bool = False
