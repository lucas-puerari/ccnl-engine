"""The closed list of the pay elements a CCNL puts in the TFR base.

Art. 2120 c. 2 c.c. counts every sum paid for the work "salvo diversa
previsione dei contratti collettivi".  Most CCNLs leave out single elements,
which say so themselves (``Allowance.tfr_relevant``,
``SupplementTfrRule``); a closed list also leaves out what has no element of
its own in the data: a whole extra month, or part of the seniority steps.
"""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.tfr.models import SupplementTfrRule

__all__ = ["CohortTfrBase", "ListedTfrBase"]


class ListedTfrBase(BaseModel):
    """What a closed list of the TFR base leaves out of it.

    Attributes:
        extra_months_out: Extra months out of the base, their ratei at the end
            included (Servizi ambientali, nota a verbale to art. 71: "la
            tredicesima mensilità è esclusa dalla base di calcolo del TFR").
        steps_out: Seniority steps of the level whose value the monthly base
            leaves out (the same, art. 71 c. 2: "con esclusione dell'importo
            maturato fino a concorrenza del valore dei primi 3,5 aumenti
            periodici"); an extra month in the base holds all of them.
        sunday_holidays: Whether the day paid for a holiday that falls on a
            Sunday enters the base.
        provenance: Source of the list.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    extra_months_out: tuple[ExtraMonthKind, ...] = ()
    steps_out: Decimal = Field(default=Decimal(0), ge=0)
    sunday_holidays: bool = True
    provenance: RuleProvenance


class CohortTfrBase(ListedTfrBase):
    """The list the workers hired by a day keep, in place of the CCNL's.

    Attributes:
        supplement_tfr: What enters the base of their overtime and premiums.
        notice: Whether their indemnity in lieu of notice enters it.
    """

    supplement_tfr: SupplementTfrRule
    notice: bool
