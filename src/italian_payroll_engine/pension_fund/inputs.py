"""Enrolment of the worker in the complementary pension fund of the CCNL."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    require_bool,
    require_date,
    require_decimal,
    require_instance,
    require_str,
)

__all__ = [
    "PENSION_FEATURE",
    "PENSION_FUND_TYPES",
    "NoPensionFund",
    "PaidAbsenceCashShares",
    "PensionFundEnrolment",
]

#: Feature reported by the errors of the pension fund enrolment.
PENSION_FEATURE = "pension_fund"

_ZERO = Decimal(0)
_ONE = Decimal(1)


@dataclass(frozen=True, slots=True)
class PaidAbsenceCashShares:
    """Regular cash shares from the month before a qualifying paid absence.

    Amounts exclude enrolment fees and any unrelated compulsory shares.
    """

    employer: Decimal
    employee: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("employer", "employee"):
            require_decimal(
                getattr(self, name),
                f"PaidAbsenceCashShares.{name}",
                feature=PENSION_FEATURE,
                minimum=_ZERO,
            )


@dataclass(frozen=True, slots=True)
class PensionFundEnrolment:
    """The worker's enrolment in a pension fund of the CCNL.

    Enrolment is voluntary (D.Lgs. 252/2005 art. 1 c. 2), so it is a fact
    of the employment, never derived from the CCNL.  The employer rate and
    its base come from the fund in ``CCNL.parameters.employer_funds``.

    Attributes:
        fund_code: Code of the fund in the CCNL data, e.g. ``"ALIFOND"``.
        employee_rate: Contribution the worker chose, as a fraction of the
            same base as the employer rate, e.g. ``Decimal("0.01")``.  It
            cannot be below the minimum of the CCNL when the bundle records
            one, except zero: a worker who confers the TFR alone, with no
            contribution of either side (D.Lgs. 252/2005 art. 8 c. 1).
        tfr_to_fund: Whether the TFR accrued is paid to the fund
            (D.Lgs. 252/2005 art. 8 c. 1-2).  Required: the choice is the
            worker's, and it moves the TFR out of the company.
        tfr_share: The share of the TFR maturando paid to the fund, when
            ``tfr_to_fund``: 1 for all of it; less for a worker enrolled in
            a compulsory scheme before 29 April 1993 who confers the share
            the agreements set, or at least 50% (D.Lgs. 252/2005 art. 8 c.
            7 lett. c), c. 9-bis from 1 July 2026).  The rest stays in the
            company or goes to the Fondo Tesoreria.
        young_member: Whether the worker belongs to the members the CCNL
            favours for the age at enrolment (Cometa: enrolled after 5
            February 2021, orafi after 31 December 2021, before turning
            35), read only by a fund with a
            ``young_member_rate``; ``None`` when not stated.
        support_contract: Whether the worker is on a sostegno all'occupazione
            contract, or in the 24 months after its conversion (DMO art. 70
            c. 8), read only by a fund with a ``support_contract_rate``;
            ``None`` when not stated.
        conventional_base: Monthly base the fund applies to the worker, read
            only by a fund on a conventional base (Previambiente: the base
            pay of the level at 1 January 1997, its contingenza and one
            scatto, e.g. 2077.84 for a quadro); ``None`` when not stated.
        seniority_to_fund: Whether the worker opted to convert the
            seniority increments into fund contributions, read only by a
            fund with a ``seniority_conversion`` (Previambiente art. 65
            lett. A) bis).  ``None``, not stated: not converted, unless the
            fund makes it the rule for the worker's hiring (Elettrici: hired
            from 2020, where ``False`` states the option for the increments).
        extra_deduction: The deduction above the annual cap the worker
            states for the tax year (D.Lgs. 252/2005 art. 8 c. 6: a worker
            first employed after its coming into force deducts, in the
            twenty years after the fifth year of membership, the room the
            first five years left, up to half the cap a year), at least zero;
            ``None`` when not stated.  The withholding agent applies it to
            the ritenute (AdE circ. 70/E/2007).
        seniority_converted_on: Date of the request of a worker already in
            service (lett. A) bis c. 6): the increments matured by then stay
            in the pay, frozen, and only the later ones are converted;
            ``None`` for a new hire who opted at the hire (c. 1).
        enrolled_on: Day the worker joined the fund, explicitly or tacitly,
            read only by a fund with an ``enrolment_fee``: the fee falls in
            the regular run of the month the fund sets from it (Fon.Te. that
            month, Fonchim the next one, Cometa a quarterly window), and a
            day before the hiring states a member who joined with an earlier
            employer, who owes none.  ``None`` when not stated: the run that
            would carry the fee of a worker who joined at the hiring has a
            ``missing_fact`` blocker.  The day does not delay the
            contributions: a run before the first one the fund collects
            takes no ``pension_fund``.
        paper_enrolment: Confirm that the member joined on paper. Otherwise
            a paper-only enrolment fee is not charged.
        cash_suspended: The fund-confirmed suspension of regular employee
            and linked employer cash shares for this run. Keep the elected
            rate and TFR destination; clear this flag when the fund resumes
            collections. Use only with a fund that records this option.
        paid_absence_cash_shares: Confirmed prior-month shares for a
            qualifying paid absence in this run. ``None`` uses ordinary
            contributions. Do not combine a carry with cash suspension.

    Raises:
        InvalidInputError: When a field is not of its type, ``fund_code``
            is empty, ``employee_rate`` is outside [0, 1], or zero with no
            TFR conferred.
    """

    fund_code: str
    employee_rate: Decimal
    tfr_to_fund: bool
    tfr_share: Decimal = _ONE
    young_member: bool | None = None
    support_contract: bool | None = None
    conventional_base: Decimal | None = None
    seniority_to_fund: bool | None = None
    seniority_converted_on: date | None = None
    extra_deduction: Decimal | None = None
    enrolled_on: date | None = None
    paper_enrolment: bool = False
    cash_suspended: bool = False
    paid_absence_cash_shares: PaidAbsenceCashShares | None = None

    @property
    def tfr_only(self) -> bool:
        """Whether the worker confers the TFR alone, with no contribution."""
        return self.employee_rate == 0

    def __post_init__(self) -> None:  # noqa: D105
        owner = "PensionFundEnrolment"
        require_str(
            self.fund_code,
            f"{owner}.fund_code",
            feature=PENSION_FEATURE,
            non_blank=True,
        )
        require_decimal(
            self.employee_rate,
            f"{owner}.employee_rate",
            feature=PENSION_FEATURE,
            minimum=_ZERO,
            maximum=_ONE,
        )
        require_bool(self.tfr_to_fund, f"{owner}.tfr_to_fund", feature=PENSION_FEATURE)
        require_bool(
            self.paper_enrolment, f"{owner}.paper_enrolment", feature=PENSION_FEATURE
        )
        require_bool(
            self.cash_suspended, f"{owner}.cash_suspended", feature=PENSION_FEATURE
        )
        require_instance(
            self.paid_absence_cash_shares,
            PaidAbsenceCashShares,
            f"{owner}.paid_absence_cash_shares",
            feature=PENSION_FEATURE,
            optional=True,
        )
        if self.cash_suspended and self.paid_absence_cash_shares is not None:
            msg = f"{owner} cannot suspend and carry cash shares in the same run"
            raise InvalidInputError(msg, feature=PENSION_FEATURE)
        if self.tfr_only and not self.tfr_to_fund:
            msg = (
                f"{owner} with employee_rate 0 confers the TFR alone: "
                "tfr_to_fund must be True"
            )
            raise InvalidInputError(msg, feature=PENSION_FEATURE)
        require_decimal(
            self.tfr_share,
            f"{owner}.tfr_share",
            feature=PENSION_FEATURE,
            positive=True,
            maximum=_ONE,
        )
        require_decimal(
            self.extra_deduction,
            f"{owner}.extra_deduction",
            feature=PENSION_FEATURE,
            minimum=_ZERO,
            optional=True,
        )
        for name in ("young_member", "support_contract", "seniority_to_fund"):
            if (value := getattr(self, name)) is not None:
                require_bool(value, f"{owner}.{name}", feature=PENSION_FEATURE)
        if self.seniority_converted_on is not None:
            require_date(
                self.seniority_converted_on,
                f"{owner}.seniority_converted_on",
                feature=PENSION_FEATURE,
            )
            if not self.seniority_to_fund:
                msg = f"{owner}.seniority_converted_on needs seniority_to_fund"
                raise InvalidInputError(msg, feature=PENSION_FEATURE)
        if self.enrolled_on is not None:
            require_date(
                self.enrolled_on, f"{owner}.enrolled_on", feature=PENSION_FEATURE
            )
        require_decimal(
            self.conventional_base,
            f"{owner}.conventional_base",
            feature=PENSION_FEATURE,
            minimum=_ZERO,
            optional=True,
        )


@dataclass(frozen=True, slots=True)
class NoPensionFund:
    """The worker is stated not enrolled in a pension fund of the CCNL.

    It is the fact ``Employment.pension_fund`` left ``None`` does not
    state: on every CCNL but domestic work, an unknown enrolment leaves the
    contributions to the fund undetermined.  Whether the TFR of a worker
    who expressed no choice goes to the fund (D.Lgs. 252/2005 art. 8 c. 7)
    is for the caller to establish: the engine does not infer it.
    """


#: Types that state the enrolment of the worker in a fund of the CCNL.
PENSION_FUND_TYPES = (PensionFundEnrolment, NoPensionFund)
