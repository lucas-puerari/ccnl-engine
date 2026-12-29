"""A yearly bonus worth a share of named monthly elements (gratifica feriale)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["HolidayBonus"]

_DECEMBER = 12


class HolidayBonus(BaseModel):
    """A bonus paid once a year as a share of the minimo and named allowances.

    Ceramica art. 44: "Nel corso del mese di luglio sarà corrisposta ai
    lavoratori una gratifica feriale nella misura del 12% del totale di
    minimo contrattuale e IPO", in twelfths of the months of service of
    the year from 1 July to 30 June, a fraction of a month over 15 days
    counting whole.  The regular run of :attr:`payment_month` pays it for
    the twelve months before that month; the run that closes an employment
    pays the twelfths of the months since the last of those windows.

    Metalmeccanica Federmeccanica Titolo IV art. 3 (22 November 2025, p. 132):
    the workers "in forza al 31 dicembre 2008 a cui si applicava la Disciplina
    Speciale, Parte Prima" have with the pay of December "un'erogazione annua
    ragguagliata a 11 ore e 10 minuti", the "Elemento individuale annuo di
    mensilizzazione", by twelfths at the end of the employment.

    Attributes:
        rate: Share of the monthly elements a full year of service pays;
            ``None`` for a bonus in :attr:`minutes`.
        minutes: Minutes of the hourly pay (the whole monthly pay over the
            hourly divisor of the CCNL) a full year pays; ``None`` for a
            bonus at a :attr:`rate`.
        name: Name of the bonus on the payslip.
        code: Code of the bonus on the payslip.
        calendar_year: Whether the year of service is the calendar year,
            paid in its own December, in place of the twelve months before
            :attr:`payment_month`.
        in_service_on: Day the employment must have been running on; ``None``
            for every worker.
        categories: Categories paid; empty for every one.
        role: Role (``Employment.roles``) paid whatever the category, for a
            worker who has left the categories since.
        base_allowances: Codes of the fixed allowances of the level that
            enter the base besides the minimo (``IPO``); the seniority and
            every other element stay out.
        payment_month: Month whose regular run pays the bonus; the window
            is the twelve months that end with the month before it, so the
            bonus is paid in February to December.
        tfr_relevant: Whether the bonus is in the TFR base; false under a
            closed list that leaves it out (Chimica art. 42).
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal | None = Field(default=None, gt=0, le=1)
    minutes: int | None = Field(default=None, gt=0)
    name: str = Field(default="Gratifica feriale", min_length=1)
    code: str = Field(default="GRATIFICA_FERIALE", min_length=1)
    calendar_year: bool = False
    in_service_on: date | None = None
    categories: tuple[WorkerCategory, ...] = ()
    role: str | None = None
    base_allowances: tuple[str, ...] = ()
    payment_month: int = Field(ge=2, le=12)
    tfr_relevant: bool = True
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_measure(self) -> Self:
        if (self.rate is None) is (self.minutes is None):
            msg = "a yearly bonus needs either a rate or the minutes"
            raise ValueError(msg)
        if self.calendar_year and self.payment_month != _DECEMBER:
            msg = "a bonus of the calendar year is paid in December"
            raise ValueError(msg)
        return self

    def covers(
        self,
        started_on: date | None,
        category: WorkerCategory | None,
        roles: frozenset[str] | None,
    ) -> bool:
        """Whether the bonus is of a worker hired on ``started_on``.

        Returns:
            ``False`` for a worker hired after :attr:`in_service_on`, or on a
            day not stated, and for one outside :attr:`categories` who does
            not hold :attr:`role`.
        """
        if self.in_service_on is not None and (
            started_on is None or started_on > self.in_service_on
        ):
            return False
        held = self.role is not None and self.role in (roles or ())
        return held or not self.categories or category in self.categories

    def needs_roles(
        self, started_on: date | None, category: WorkerCategory | None
    ) -> bool:
        """Whether the bonus turns on the roles of a worker who states none.

        Returns:
            ``True`` for a worker hired by :attr:`in_service_on`, outside
            :attr:`categories`, whom :attr:`role` would cover.
        """
        return (
            self.role is not None
            and self.covers(started_on, category, frozenset({self.role}))
            and not self.covers(started_on, category, None)
        )
