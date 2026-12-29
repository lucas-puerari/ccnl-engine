"""Fixed-term contract and the facts of its NASpI surcharge.

L. 92/2012 art. 2 c. 28 charges the employer of a fixed-term worker an
additional NASpI contribution of 1.4% of the INPS base, raised by 0.5
points at each renewal of the contract (period added by D.L. 87/2018
art. 3 c. 2).  C. 29 lists the contracts the surcharge does not apply to;
whether one of them applies, and how many renewals the contract follows,
are facts of the contract the caller states.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum
from typing import Literal

from italian_payroll_engine.validators import (
    parse_enum,
    require_bool,
    require_date,
    require_int,
)

__all__ = ["FixedTerm", "NaspiExclusion"]

_FEATURE = "contract_type"


class NaspiExclusion(StrEnum):
    """Why the NASpI surcharge of a fixed-term contract is not charged.

    Sources: L. 92/2012 art. 2 c. 28-29 and D.L. 87/2018 art. 1 c. 3, text
    in force on Normattiva on 7 October 2026; INPS circ. 121/2019 par. 2.2
    and 2.4.  Apprentices (c. 29 lett. c) are not a reason here: an
    apprenticeship is an :class:`~italian_payroll_engine.employment.inputs.Apprentice`
    contract,
    which never pays the surcharge.  Operai agricoli
    (c. 3) are not a reason either: the bundle marks the categories of the
    sector the whole article does not apply to.

    Attributes:
        NONE: No exclusion: the surcharge and its renewal increase apply.
        REPLACEMENT: Hired to replace absent workers (c. 29 lett. a).
        SEASONAL: Hired for the seasonal activities of DPR 1525/1963, or
            for those of the CCNLs of the provincia di Bolzano signed by 31
            December 2019 (c. 29 lett. b and b-bis).
        PUBLIC_ADMINISTRATION: Employed by a public administration of
            art. 1 c. 2 D.Lgs. 165/2001 (c. 29 lett. d).
        SHORT_SERVICE: Special services of at most three days in tourism
            and public establishments, D.Lgs. 81/2015 art. 29 c. 2 lett. b
            (c. 29 lett. d-bis).
        RESEARCH: Teaching or research at a private university, a public
            research institute, a public company promoting research or a
            private research body: the 1.4% applies, the renewal increase
            does not (D.L. 87/2018 art. 1 c. 3).
    """

    NONE = "none"
    REPLACEMENT = "replacement"
    SEASONAL = "seasonal"
    PUBLIC_ADMINISTRATION = "public_administration"
    SHORT_SERVICE = "short_service"
    RESEARCH = "research"

    @property
    def excludes_surcharge(self) -> bool:
        """Whether the whole surcharge of c. 28 is not charged."""
        return self not in {NaspiExclusion.NONE, NaspiExclusion.RESEARCH}

    @property
    def excludes_renewal_increase(self) -> bool:
        """Whether the 0.5-point increase per renewal is not charged."""
        return self is not NaspiExclusion.NONE


@dataclass(frozen=True, slots=True)
class FixedTerm:
    """Fixed-term contract, which may owe the NASpI surcharge.

    Attributes:
        renewals: Renewals of the fixed-term contract with the same
            employer, this contract being the last, signed from 14 July
            2018 (INPS circ. 121/2019 par. 2.3: earlier renewals are not
            counted).  A prorogation of the term is not a renewal.  Each
            renewal raises the surcharge by 0.5 points.  ``None`` means
            not known: a run that owes the increase has a ``missing_fact``
            blocker.
        naspi_exclusion: The exclusion of c. 29 the contract falls in,
            :attr:`NaspiExclusion.NONE` when none.  ``None`` means not
            known: a run whose sector charges the surcharge has a
            ``missing_fact`` blocker.
        qualifying_years: Consecutive calendar years, up to the year
            before the run, the worker worked for the employer at least the
            days a CCNL element asks (operai agricoli art. 54-bis: 150 days).
            ``None`` means not known: a run that pays such an element raises
            ``MissingRequiredFactError``.
        peak_period: Whether the contract is for an intensification of the
            activity in given periods of the year (Pubblici esercizi art.
            90: festivities, events, promotions, the seasonal peaks of a
            business open all year).  ``None`` means not known: a CCNL that
            spares such contracts its new-hire ramp of the permits (art.
            114 c. 5) applies it and marks the balance inexact.
        planned_months: Length of the contract in months as agreed, its
            extensions included ("durata prevista"), for a CCNL that scales
            the sickness of a short contract by it (Chimica art. 40 B-C: up
            to 9 months, 1, 2 and 3 years).  ``None`` means not known:
            a sickness episode such a CCNL scales raises
            ``MissingRequiredFactError``, or has a ``missing_fact`` blocker
            where the CCNL scales the days in direct proportion
            (Federmeccanica Titolo I art. 4).  With ``entry_pay`` it is the
            length first agreed, without the extensions, and needed.
        term_ends_on: Last day of the term agreed in the contract ("termine
            del periodo di ingaggio"), its extensions included, for the
            surcharge of the days past it (D.Lgs. 81/2015 art. 22) and for a
            CCNL that pays the remaining pay of a contract ended before it
            (Turismo art. 211, Pubblici esercizi arts. 96-97), or raises the
            pay by the length of the engagement (Pubblici esercizi art. 95).
            ``None`` means not known: the run of such an end has a
            ``missing_fact`` blocker, a run of such a raise raises
            ``MissingRequiredFactError``.
        first_term_ends_on: Last day of the term first agreed, when it was
            extended after, for a fund that reads the first length alone
            (FISM, accord of 2026, art. 6).  ``None``: never extended.
        entry_pay: Whether the contract is one of reinsertion the CCNL places
            below the level of its duties (Comunicazione artigianato art. 38
            bis: two levels in the first half, one in the second).  The caller
            states the level of the duties.
        paid_as_permanent: Whether the employer pays the worker as a permanent
            one, where the CCNL lets it and else pays him by the hour with a
            percentage (operai agricoli artt. 21-22: who has more than 100
            days a year guaranteed, or 180 in one employment).

    Raises:
        InvalidInputError: When ``renewals`` or ``qualifying_years`` is not
            a non-negative int, ``planned_months`` not a positive int,
            ``term_ends_on`` or ``first_term_ends_on`` not a date,
            ``naspi_exclusion`` names no exclusion or ``peak_period``,
            ``entry_pay`` or ``paid_as_permanent`` is not a bool.
    """

    renewals: int | None = None
    naspi_exclusion: NaspiExclusion | None = None
    qualifying_years: int | None = None
    peak_period: bool | None = None
    planned_months: int | None = None
    term_ends_on: date | None = None
    first_term_ends_on: date | None = None
    entry_pay: bool = False
    paid_as_permanent: bool = False
    type: Literal["fixed_term"] = field(default="fixed_term", init=False)

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("renewals", "qualifying_years"):
            require_int(
                getattr(self, name),
                f"FixedTerm.{name}",
                feature=_FEATURE,
                minimum=0,
                optional=True,
            )
        require_int(
            self.planned_months,
            "FixedTerm.planned_months",
            feature="sickness",
            minimum=1,
            optional=True,
        )
        require_date(
            self.term_ends_on,
            "FixedTerm.term_ends_on",
            feature="termination_notice",
            optional=True,
        )
        require_date(
            self.first_term_ends_on,
            "FixedTerm.first_term_ends_on",
            feature="health_fund",
            optional=True,
        )
        if self.naspi_exclusion is not None:
            exclusion = parse_enum(
                self.naspi_exclusion,
                NaspiExclusion,
                "FixedTerm.naspi_exclusion",
                feature=_FEATURE,
            )
            object.__setattr__(self, "naspi_exclusion", exclusion)
        for name in ("entry_pay", "paid_as_permanent"):
            require_bool(getattr(self, name), f"FixedTerm.{name}", feature=_FEATURE)
        if self.peak_period is not None:
            require_bool(self.peak_period, "FixedTerm.peak_period", feature=_FEATURE)

    @property
    def seasonal_or_peak(self) -> bool | None:
        """Whether the contract is a seasonal or a peak-period fixed term.

        Pubblici esercizi art. 89 c. 2 reads the seasonal contracts on the
        list of DPR 1525/1963 (``naspi_exclusion`` seasonal); art. 90 names
        the peak periods (``peak_period``).

        Returns:
            ``True`` when either is stated, ``None`` when neither is and one
            is not known, else ``False``.
        """
        if self.naspi_exclusion is NaspiExclusion.SEASONAL or self.peak_period:
            return True
        if self.naspi_exclusion is None or self.peak_period is None:
            return None
        return False
