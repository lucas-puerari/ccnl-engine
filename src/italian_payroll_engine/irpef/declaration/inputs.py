"""Tax facts of the worker declared once for the tax year."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from italian_payroll_engine.collection.validators import (
    frozenset_of,
    items_of_type,
    tuple_of,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.regime.models import SubstituteTaxRegime
from italian_payroll_engine.tax_credit.foreign.inputs import (
    ForeignTaxPaid,
    check_one_per_state,
)
from italian_payroll_engine.validators import (
    parse_enum,
    require_bool,
    require_decimal,
    require_instance,
    require_int,
)
from italian_payroll_engine.withholding.deferral.inputs import (
    ShortfallDeferralRequest,
)

__all__ = [
    "ForeignTaxPaid",
    "PriorYearTaxFacts",
    "ShortfallDeferralRequest",
    "SubstituteTaxRegime",
]

_FEATURE = "prior_year_tax_facts"


@dataclass(frozen=True, slots=True)
class PriorYearTaxFacts:
    """Prior-year income, written waivers and requests of the tax year.

    The single source of the requirements the preferential regimes check:
    the premio di risultato (L. 208/2015 art. 1 c. 182, prior-year income
    up to 80,000 EUR), the renewal increments (L. 199/2025 art. 1 c. 7, 2025
    income up to 33,000 EUR) and the night, holiday and shift supplements
    (L. 199/2025 art. 1 cc. 10-11, 2025 income up to 40,000 EUR).  For a
    2026 payment the prior year is 2025, the reference year of both
    L. 199/2025 regimes.

    Attributes:
        employment_income: Employment income (reddito di lavoro dipendente)
            of the year before the tax year, in EUR, ``>= 0``.  ``None``
            means not known: the PdR substitute rate is not applied and the
            L. 199/2025 regimes are ``unknown``, so the result is
            provisional.
        waived_regimes: Regimes the worker renounced in writing; their
            amounts are taxed as ordinary income.  String values are
            accepted and normalized.
        shortfall_deferral: The worker's written request to have the IRPEF
            the conguaglio cannot withhold for lack of pay withheld on the
            payslips of the next year, with interest (art. 23 c. 3 DPR
            600/1973).  ``None``: what is not withheld is communicated to
            the worker.  Read on the conguaglio only.
        foreign_taxes: Foreign tax paid on employment income of the tax
            year, one entry per State, credited at the conguaglio (art. 165
            TUIR, art. 23 c. 3 DPR 600/1973).  A list is accepted and
            stored as a tuple.
        net_income_biennio: Reddito complessivo netto of the second and of
            the first year before the tax year, in EUR, each ``>= 0``: the
            rate of the separate taxation of arrears is the one of half
            their sum (art. 21 cc. 1, 3 TUIR).  ``None`` when not known.
        special_supplement_requested: Whether the worker asked in writing,
            attesting ``employment_income``, for the trattamento integrativo
            speciale of L. 199/2025 art. 1 cc. 18-20 (c. 20).
        arrears_unused_deductions: The deductions of art. 12 and art. 13
            cc. 1-2 TUIR the worker declared not used in the years of the
            una tantum the engine pays as arrears (art. 21 c. 4 TUIR), in
            EUR, ``>= 0``.  ``None`` when not declared.
        pay_above_ccnl: The pay above the CCNL the worker received in the
            year before (superminimi, premi, other pay subject to
            contributions), in EUR, ``>= 0``, which reduces the elemento
            perequativo "fino a concorrenza" (Federmeccanica art. 13).
            ``None`` when not stated: the run reads the individual elements
            and names the missing fact.
        unpaid_absence_days: Calendar days of the year before on which the
            worker was absent without pay, ``>= 0``: an element paid "in
            proporzione alle giornate di effettiva prestazione" of that year
            leaves them out (Turismo art. 13 c. 5).  ``None`` when not
            stated: such an element names the missing fact.
        unprotected_absence_months: Months of the year before with at most 15 days
            of work for an absence the CCNL does not protect, 0 to 12: an element
            paid by the months worked leaves them out (Telecomunicazioni art. 56
            c. 3, which protects the permits of L. 104/1992, the maternity leave,
            the permits of art. 7 D.Lgs. 119/2011 and the pregnancy at risk).
            ``None`` when not stated: every month counts, with a notice.

    Raises:
        InvalidInputError: When ``employment_income`` is not a finite,
            non-negative ``Decimal``, a waiver names no regime,
            ``shortfall_deferral`` is not a request, two foreign taxes
            name the same State, ``net_income_biennio`` is not two
            non-negative amounts, ``special_supplement_requested`` is not
            a bool, or ``arrears_unused_deductions``, ``pay_above_ccnl``,
            ``unpaid_absence_days`` or ``unprotected_absence_months`` is negative.
    """

    employment_income: Decimal | None = None
    waived_regimes: frozenset[SubstituteTaxRegime] = frozenset()
    shortfall_deferral: ShortfallDeferralRequest | None = None
    foreign_taxes: tuple[ForeignTaxPaid, ...] = ()
    net_income_biennio: tuple[Decimal, Decimal] | None = None
    special_supplement_requested: bool = False
    arrears_unused_deductions: Decimal | None = None
    pay_above_ccnl: Decimal | None = None
    unpaid_absence_days: int | None = None
    unprotected_absence_months: int | None = None

    def __post_init__(self) -> None:  # noqa: D105
        owner = "PriorYearTaxFacts"
        require_int(
            self.unpaid_absence_days,
            f"{owner}.unpaid_absence_days",
            feature=_FEATURE,
            minimum=0,
            maximum=366,
            optional=True,
        )
        require_int(
            self.unprotected_absence_months,
            f"{owner}.unprotected_absence_months",
            feature=_FEATURE,
            minimum=0,
            maximum=12,
            optional=True,
        )
        for name in ("arrears_unused_deductions", "pay_above_ccnl"):
            require_decimal(
                getattr(self, name),
                f"{owner}.{name}",
                feature=_FEATURE,
                minimum=Decimal(0),
                optional=True,
            )
        require_decimal(
            self.employment_income,
            f"{owner}.employment_income",
            feature=_FEATURE,
            minimum=Decimal(0),
            optional=True,
        )
        waived = frozenset_of(
            self.waived_regimes, f"{owner}.waived_regimes", _regime, feature=_FEATURE
        )
        object.__setattr__(self, "waived_regimes", waived)
        require_instance(
            self.shortfall_deferral,
            ShortfallDeferralRequest,
            f"{owner}.shortfall_deferral",
            feature=_FEATURE,
            optional=True,
        )
        taxes = tuple_of(
            self.foreign_taxes,
            f"{owner}.foreign_taxes",
            items_of_type(ForeignTaxPaid, feature=_FEATURE),
            feature=_FEATURE,
        )
        check_one_per_state(taxes)
        object.__setattr__(self, "foreign_taxes", taxes)
        require_bool(
            self.special_supplement_requested,
            f"{owner}.special_supplement_requested",
            feature=_FEATURE,
        )
        biennio: object = self.net_income_biennio
        if biennio is not None:
            if not isinstance(biennio, tuple) or len(biennio) != 2:
                msg = f"{owner}.net_income_biennio must be a tuple of two amounts"
                raise InvalidInputError(
                    msg, field=f"{owner}.net_income_biennio", feature=_FEATURE
                )
            for i, income in enumerate(biennio):
                require_decimal(
                    income,
                    f"{owner}.net_income_biennio[{i}]",
                    feature=_FEATURE,
                    minimum=Decimal(0),
                )


def _regime(value: object, path: str) -> SubstituteTaxRegime:
    return parse_enum(value, SubstituteTaxRegime, path, feature=_FEATURE)
