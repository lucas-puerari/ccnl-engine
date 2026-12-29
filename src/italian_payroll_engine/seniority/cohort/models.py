"""The increments of the staff in service on a day of an old renewal."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.employment.category.models import WorkerCategory

__all__ = ["FrozenCohort", "InServiceCohort"]


class InServiceCohort(BaseModel):
    """A higher maximum of increments for the staff in service on a day.

    BCC artt. 101 and 113: "al personale in servizio alla data del
    31.12.1997, gli scatti di anzianità competono nel numero massimo di 12"
    (9 for the 3rd and 4th level of the quadri direttivi), where the others
    have 8 (7).

    Attributes:
        in_service_on: The day the worker must have been in service on.
        maximum_count: The maximum of the cohort.
        maximum_count_by_level: The maximum of the cohort by level code.
        legacy_section: Whether the cohort is only of the employers of the
            legacy section of the CCNL (``True``) or only of the others
            (``False``, Logistica art. 17, norma transitoria "Ex CCNL
            autotrasporto": 8 increments); ``None`` for all.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    in_service_on: date
    maximum_count: int = Field(ge=0)
    maximum_count_by_level: Mapping[str, int] = Field(default_factory=dict)
    legacy_section: bool | None = None


class FrozenCohort(BaseModel):
    """The staff whose increments matured by a day keep their amount.

    Terme art. 36, norme transitorie: the workers "in forza alla data del 31
    dicembre 1979 [...] manterranno in cifra gli importi degli scatti già
    maturati" and have a maximum of their own.  Both are on the payslip, not
    in the CCNL: the worker states them (``SeniorityFact.earned``).

    Attributes:
        in_service_on: The day the worker must have been in service on.
        categories: The categories the clause names.
        legacy_section: Whether the cohort is only of the employers of the
            legacy section (Logistica art. 17, norma transitoria "Ex CCNL
            magazzini generali": the increments matured at 30 December 1983
            "saranno definitivamente congelati").
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    in_service_on: date
    categories: tuple[WorkerCategory, ...] = Field(min_length=1)
    legacy_section: bool = False
