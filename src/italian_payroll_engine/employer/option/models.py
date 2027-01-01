"""The employer options a CCNL offers: an alternative the employer chooses.

A CCNL may leave the employer a choice between treatments of the same
institute (Logistica Confetra art. 60 c. 7: the patron saint holiday of
the travelling staff, or 10 hours of paid permits a year in its place).
The CCNL declares the option (``parameters.employer_options``) with its
choices and, when the text or a maintainer decision fixes one, the
default; the employer states its choice (``EmployerProfile.options``).
The engine reads an option only where the CCNL declares it, and only the
options it knows how to apply (:data:`KNOWN_OPTIONS`): an option a CCNL
declares and the engine never reads would mislead the caller.
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "ASSOCIATION_SHARE",
    "ASSOCIATION_SHARE_DUE",
    "ASSOCIATION_SHARE_NOT_DUE",
    "EQUALISATION",
    "EQUALISATION_NOT_DUE",
    "EQUALISATION_NO_AGREEMENT",
    "EQUALISATION_SPECIAL_TRANSPORT",
    "GUARANTEE",
    "GUARANTEE_CASH",
    "GUARANTEE_NOT_DUE",
    "GUARANTEE_WELFARE",
    "INAIL_ADVANCE",
    "INAIL_ADVANCE_AUTHORISED",
    "INTEGRATIVE",
    "INTEGRATIVE_AGREEMENT",
    "INTEGRATIVE_LEAVE",
    "INTEGRATIVE_NO_AGREEMENT",
    "KNOWN_OPTIONS",
    "OIL_SECTOR",
    "OIL_SECTOR_GPL",
    "OIL_SECTOR_LUBRICANTS",
    "PATRON_HOLIDAY",
    "PATRON_PERMITS",
    "PATRON_REPLACED",
    "SEASONAL",
    "SEASONAL_ORDINARY",
    "SEASONAL_SEASONAL",
    "SHORT_APPLIED",
    "SHORT_NOT_APPLIED",
    "SHORT_SICKNESS",
    "EmployerOption",
    "check_declared",
]

#: The share of a contractual fund the members of one association do not owe
#: (Logistica art. 66, nota a verbale of the FAI: 0.6% to the FASC).
ASSOCIATION_SHARE = "fund_association_share"
#: Choice of :data:`ASSOCIATION_SHARE`: the firm owes the whole rate.
ASSOCIATION_SHARE_DUE = "due"
#: Choice of :data:`ASSOCIATION_SHARE`: the firm is a member and owes less.
ASSOCIATION_SHARE_NOT_DUE = "not_due"

#: The patron saint holiday, or paid permits in its place (Logistica art. 60
#: c. 7).
PATRON_PERMITS = "patron_permits"
#: Choice of :data:`PATRON_PERMITS`: the patron is a holiday.
PATRON_HOLIDAY = "holiday"
#: Choice of :data:`PATRON_PERMITS`: paid permits replace the patron holiday.
PATRON_REPLACED = "permits"

#: The deductions on the short sickness events of a company whose yearly
#: absence rate reached the threshold of the CCNL (Igiene ambientale art.
#: 43 G: 4.7%).
SHORT_SICKNESS = "short_sickness_deductions"
#: Choice of :data:`SHORT_SICKNESS`: the deductions apply.
SHORT_APPLIED = "applied"
#: Choice of :data:`SHORT_SICKNESS`: the deductions do not apply.
SHORT_NOT_APPLIED = "not_applied"

#: How the employer settles a guarantee element without second-level pay
#: (Turismo art. 13 cc. 10, 11 and 13).
GUARANTEE = "guarantee_element"
#: Choice of :data:`GUARANTEE`: paid in cash with the pay of its month.
GUARANTEE_CASH = "cash"
#: Choice of :data:`GUARANTEE`: a company or territorial agreement turns it
#: into welfare (c. 11).
GUARANTEE_WELFARE = "welfare"
#: Choice of :data:`GUARANTEE`: not owed (no platform presented, or the
#: crisis exemption the signatories assessed, c. 13).
GUARANTEE_NOT_DUE = "not_due"

#: The trattamento integrativo tied to a company agreement on the working
#: time (Autoferrotranvieri, intesa 11 dicembre 2024 p. 2 punto 3).
INTEGRATIVE = "integrative_treatment"
#: Choice of :data:`INTEGRATIVE`: the company agreement is in force, the
#: whole amount is paid.
INTEGRATIVE_AGREEMENT = "company_agreement"
#: Choice of :data:`INTEGRATIVE`: no company agreement, the share the CCNL
#: owes without it is paid.
INTEGRATIVE_NO_AGREEMENT = "no_agreement"
#: Choice of :data:`INTEGRATIVE`: the company parties turned that share into
#: paid days off, no cash is paid.
INTEGRATIVE_LEAVE = "paid_leave"

#: Whether the employer is a seasonal business, which a CCNL may give a
#: notice of its own (Industria turistica art. 331).
SEASONAL = "seasonal_business"
#: Choice of :data:`SEASONAL`: a business open the whole year.
SEASONAL_ORDINARY = "ordinary"
#: Choice of :data:`SEASONAL`: a seasonal business.
SEASONAL_SEASONAL = "seasonal"

#: The elemento perequativo of a territory whose second-level agreement was
#: not reached (Logistica art. 38 c. 5).
EQUALISATION = "equalisation_element"
#: Choice of :data:`EQUALISATION`: an agreement applies, or the terms of the
#: procedure of art. 38 c. 2 are still running.
EQUALISATION_NOT_DUE = "not_due"
#: Choice of :data:`EQUALISATION`: the terms passed without an agreement, the
#: element is owed.
EQUALISATION_NO_AGREEMENT = "no_agreement"
#: Choice of :data:`EQUALISATION`: a special transport firm, which no territorial
#: agreement covers, owes a larger allowance instead (Logistica art. 45 c. 2).
EQUALISATION_SPECIAL_TRANSPORT = "special_transport"
#: Which of the two sectors of the chapter "Lubrificanti e GPL" the firm is of
#: (Chimica art. 50, note 1: the elemento perequativo is of the GPL alone).
OIL_SECTOR = "oil_sector"
#: Choice of :data:`OIL_SECTOR`: a firm of the GPL.
OIL_SECTOR_GPL = "gpl"
#: Choice of :data:`OIL_SECTOR`: a firm of the lubricants.
OIL_SECTOR_LUBRICANTS = "lubricants"
#: Whether INAIL has authorised the contractual employer advance.
INAIL_ADVANCE = "inail_advance"
#: Choice of :data:`INAIL_ADVANCE`: the employer has authorisation.
INAIL_ADVANCE_AUTHORISED = "authorised"
#: Whether a regional sickness mutual fund has been established.
SICKNESS_FUND = "regional_sickness_fund"
#: No regional fund exists for this worker.
SICKNESS_FUND_ABSENT = "unestablished"
#: The options the engine applies, with the choices it knows for each.
KNOWN_OPTIONS: Mapping[str, frozenset[str]] = MappingProxyType({
    ASSOCIATION_SHARE: frozenset({ASSOCIATION_SHARE_DUE, ASSOCIATION_SHARE_NOT_DUE}),
    PATRON_PERMITS: frozenset({PATRON_HOLIDAY, PATRON_REPLACED}),
    SHORT_SICKNESS: frozenset({SHORT_APPLIED, SHORT_NOT_APPLIED}),
    GUARANTEE: frozenset({GUARANTEE_CASH, GUARANTEE_WELFARE, GUARANTEE_NOT_DUE}),
    INTEGRATIVE: frozenset({
        INTEGRATIVE_AGREEMENT,
        INTEGRATIVE_NO_AGREEMENT,
        INTEGRATIVE_LEAVE,
    }),
    EQUALISATION: frozenset({
        EQUALISATION_NOT_DUE,
        EQUALISATION_NO_AGREEMENT,
        EQUALISATION_SPECIAL_TRANSPORT,
    }),
    OIL_SECTOR: frozenset({OIL_SECTOR_GPL, OIL_SECTOR_LUBRICANTS}),
    SEASONAL: frozenset({SEASONAL_ORDINARY, SEASONAL_SEASONAL}),
    INAIL_ADVANCE: frozenset({"not_authorised", INAIL_ADVANCE_AUTHORISED}),
    SICKNESS_FUND: frozenset({
        "ordinary",
        SICKNESS_FUND_ABSENT,
        "established_nonmember",
    }),
})


class EmployerOption(BaseModel):
    """An alternative of a CCNL the employer chooses.

    Attributes:
        choices: The alternatives, lower snake case codes, at least two.
        default: The choice that applies when the employer states none:
            the base case of the text, or the one a maintainer decision
            fixes.  ``None`` when neither fixes one: a run that reads the
            option without a stated choice has a ``missing_fact`` blocker.
        in_force_section_only: Whether only the firms of the section in force
            have the alternative, those of the legacy section
            (``EmployerProfile.legacy_section_applicable``) taking the
            default (Logistica: art. 60 c. 7 has no equal in art. 71).
        provenance: Source of the option and of its default.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    choices: tuple[str, ...] = Field(min_length=2)
    default: str | None = None
    in_force_section_only: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if len(set(self.choices)) != len(self.choices):
            msg = f"choices must be distinct; got {list(self.choices)}"
            raise ValueError(msg)
        if self.default is not None and self.default not in self.choices:
            msg = f"default {self.default!r} is not one of {list(self.choices)}"
            raise ValueError(msg)
        if self.in_force_section_only and self.default is None:
            msg = "an option of the section in force needs a default for the other"
            raise ValueError(msg)
        return self


def check_declared(options: Mapping[str, EmployerOption]) -> None:
    """Check the options of a CCNL are ones the engine applies.

    Raises:
        ValueError: When a code is not in :data:`KNOWN_OPTIONS` or a choice
            is not one the engine knows for it.
    """
    for code, option in options.items():
        known = KNOWN_OPTIONS.get(code)
        if known is None:
            msg = f"employer option {code!r} is not one the engine applies"
            raise ValueError(msg)
        unknown = sorted(set(option.choices) - known)
        if unknown:
            msg = f"employer option {code!r} has choices the engine ignores: {unknown}"
            raise ValueError(msg)
