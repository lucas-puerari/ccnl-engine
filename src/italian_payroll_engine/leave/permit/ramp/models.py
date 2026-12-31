"""The new-hire ramp of a permit bucket: reduced hours by months of service."""

from __future__ import annotations

from collections.abc import Mapping  # noqa: TC003
from datetime import date  # noqa: TC003
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001
from italian_payroll_engine.types import FrozenDict

__all__ = ["NewHireRamp", "RampStep", "check_steps"]

_ZERO = Decimal(0)
_ONE = Decimal(1)


class RampStep(BaseModel):
    """Share of the hours a new hire accrues from a seniority on.

    Attributes:
        service_months_min: Months since the hire from which the share
            applies.
        share: Share of the yearly hours accrued, from 0 to 1.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    service_months_min: int = Field(ge=0)
    share: Decimal = Field(ge=_ZERO, le=_ONE)


def check_steps(steps: tuple[RampStep, ...]) -> None:
    """Check the steps of a ramp start at 0 months and run in order.

    Raises:
        ValueError: When they do not.
    """
    months = [s.service_months_min for s in steps]
    if months[0] != 0 or months != sorted(set(months)):
        msg = f"ramp steps must start at 0 months, in order; got {months}"
        raise ValueError(msg)


class NewHireRamp(BaseModel):
    """Reduced hours of the workers hired after a date, by months of service.

    Attributes:
        hired_after: The ramp applies to the workers hired after this day.
        hired_until: The ramp applies to the workers hired up to this day
            included (Studi Art. 91 c.3: the hires within the term of the
            contract); ``None`` for every later hire.
        headcount_max: The ramp applies to an employer with at most this
            many employees (Farmacie Art. 24: "fino a 40 dipendenti");
            ``None`` for any employer.
        excluded_subsectors: Employer sub-sectors the ramp does not reach
            (Distribuzione cooperativa art. 147 (2024): the small imprese
            minori grant their hours "per tutti i lavoratori dipendenti").
        steps: Shares by months since the hire; the first starts at 0.
        seasonal_terms_excluded: The ramp does not reach a seasonal or peak
            fixed-term contract (Pubblici esercizi art. 114 c. 5).
        sector_seniority: The ramp counts the recognised seniority when
            longer than the months since the hire (art. 114 c. 6).
        whole_from: Months since the hire the hours are whole from, by role
            of the worker (``Employment.roles``); the ramp then reaches only
            who holds one (Logistica art. 4 bis c. 3: the hires of a plan
            agreed with the unions, whole "dal quarto anno", "dal terzo" for
            a firm with public incentives); empty for every new hire.
        provenance: Source of the ramp.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hired_after: date
    hired_until: date | None = None
    headcount_max: int | None = Field(default=None, ge=1)
    excluded_subsectors: tuple[str, ...] = ()
    steps: tuple[RampStep, ...] = Field(min_length=1)
    seasonal_terms_excluded: bool = False
    sector_seniority: bool = False
    whole_from: Mapping[str, int] = Field(default_factory=dict)
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        check_steps(self.steps)
        object.__setattr__(  # noqa: PLC2801
            self, "whole_from", FrozenDict(self.whole_from)
        )
        return self

    def covers(self, headcount: int, subsector: str | None = None) -> bool:
        """Return whether the ramp applies to an employer of ``headcount``.

        Returns:
            ``False`` above :attr:`headcount_max` or for a ``subsector`` of
            :attr:`excluded_subsectors`.
        """
        if subsector is not None and subsector in self.excluded_subsectors:
            return False
        return self.headcount_max is None or headcount <= self.headcount_max

    def share(self, hired_on: date, service_months: int) -> Decimal:
        """Return the share of the hours a worker hired on ``hired_on`` accrues.

        Returns:
            1 for a worker hired on or before :attr:`hired_after` or after
            :attr:`hired_until`, else the share of the last step
            ``service_months`` reached.
        """
        until = self.hired_until
        if hired_on <= self.hired_after or (until is not None and hired_on > until):
            return _ONE
        reached = [s for s in self.steps if s.service_months_min <= service_months]
        return reached[-1].share
