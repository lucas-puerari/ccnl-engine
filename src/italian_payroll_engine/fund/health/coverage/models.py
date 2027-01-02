"""The employers and the contracts a contractual fund is for."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Literal, Self

from pydantic import Field, model_validator

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.fund.health.floor.models import FundFloor
from italian_payroll_engine.fund.health.subsector.models import EmployerSubsectors

if TYPE_CHECKING:
    from italian_payroll_engine.employer.inputs import EmployerProfile

__all__ = ["FundScope", "RateBase"]

#: Pay a rate of a fund is read on (``fund.health.rules.fund_rate_base``).
type RateBase = Literal["minimum", "monthly_pay", "listed_pay", "inps_pay"]


class FundScope(EmployerSubsectors):
    """The limits of a fund that are not the category, the level or the hours.

    Attributes:
        inps_sectors: INPS sectors of the employers that owe the fund
            (Logistica art. 66, FASC: "aziende inquadrate, agli effetti
            contributivi, nel settore terziario"); empty for every one.  An
            unstated sector owes none: a CCNL of more than one sector already
            has a blocker that asks for it.
        legacy_section_excluded: Whether the employers of the separate legacy
            section (``EmployerProfile.legacy_section_applicable``) owe none.
        apprentices_excluded: Whether the apprentices are left out.
        probation_arrears: Whether a fund that ``excludes_probation`` is owed
            from the hire once the probation is over: a fund of rates of the
            ``listed_pay`` alone, the base that holds the months gone by.
        unlisted_allowances: Codes of the fixed allowances of the level a
            ``rate_base`` of ``listed_pay`` leaves out.
        rate_individual: Whether a rate of the ``minimum`` base reads the
            individual elements of the worker too: a "paga base di fatto" is
            the minimo with the superminimo (Edilizia ANCE art. 24).
        floor: The least employer share of a month, for each worker (FNAPE);
            ``None`` without one.
        disputed_solidarity: Rate of a solidarity contribution INPS asks for on
            the firm share and the run leaves out, with a notice (FASC).
        association_share: Part of the rate of the firm the members of an
            association do not owe
            (:mod:`~italian_payroll_engine.fund.health.association.rules`; FASC, FAI).
        first_term_alone: Whether the months of a fixed term are those first
            agreed, without the extensions (FISM: "anche se seguita da proroga").
        in_place_of: Code of the pension fund of the CCNL whose firm share is
            not owed to the workers this fund covers (Logistica art. 50 c. 2,
            Priamo); ``None`` for none.

    Raises:
        ValueError: When ``unlisted_allowances`` is stated for another base
            or ``probation_arrears`` without ``excludes_probation``, for
            another base or for a fund with a fixed amount.
    """

    inps_sectors: frozenset[TaxSector] = frozenset()
    legacy_section_excluded: bool = False
    apprentices_excluded: bool = False
    probation_arrears: bool = False
    unlisted_allowances: frozenset[str] = frozenset()
    rate_individual: bool = False
    floor: FundFloor | None = None
    disputed_solidarity: Decimal = Field(default=Decimal(0), ge=0, lt=1)
    association_share: Decimal = Field(default=Decimal(0), ge=0, lt=1)
    first_term_alone: bool = False
    in_place_of: str | None = None

    @model_validator(mode="after")
    def _check_scope(self) -> Self:
        if self.unlisted_allowances and getattr(self, "rate_base", "") != "listed_pay":
            msg = "unlisted_allowances needs a rate_base of listed_pay"
            raise ValueError(msg)
        if self.probation_arrears and not getattr(self, "excludes_probation", False):
            msg = "probation_arrears needs excludes_probation"
            raise ValueError(msg)
        if self.probation_arrears and not self._of_listed_pay():
            msg = "probation_arrears needs rates of a rate_base of listed_pay"
            raise ValueError(msg)
        return self

    def _of_listed_pay(self) -> bool:
        """Whether every share of the fund is a rate of the listed pay.

        Returns:
            ``False`` for another base and for a fixed amount, monthly or yearly.
        """
        if not hasattr(self, "rate_base") or self.rate_base != "listed_pay":
            return False
        names = ("employer", "reduced_employer", "employee", "reduced_employee")
        shares = (getattr(self, name, None) for name in names)
        return all(
            share.monthly is None and share.annual is None
            for share in shares
            if share is not None
        )

    def in_scope(self, employer: EmployerProfile, contract_type: object) -> bool:
        """Return whether the fund is for the employer and the contract.

        Returns:
            ``False`` for another sub-sector or INPS sector, for the legacy
            section when it is left out, and for an apprentice likewise.
        """
        if self.legacy_section_excluded and employer.legacy_section_applicable:
            return False
        if self.apprentices_excluded and isinstance(contract_type, Apprentice):
            return False
        if self.inps_sectors and employer.inps_sector not in self.inps_sectors:
            return False
        return self.covers_subsector(employer.subsector)
