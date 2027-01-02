"""Variable-pay events: bonus, fringe, welfare, bilateral fund, travel."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    require_bool,
    require_choice,
    require_code,
    require_date,
    require_decimal,
)

if TYPE_CHECKING:
    from datetime import date

_ZERO = Decimal(0)
_ONE = Decimal(1)
_BONUS_KINDS = (
    "bonus",
    "productivity_bonus",
    "contract_renewal",
    "commission",
    "family_allowance",
    "bilateral_income_support",
)


def check_amount(event_date: object, amount: object, event: str, feature: str) -> None:
    """Reject an event without a date or with a negative amount."""
    require_date(event_date, f"{event}.event_date", feature=feature)
    require_decimal(amount, f"{event}.amount", feature=feature, minimum=_ZERO)


__all__ = [
    "BilateralFundEvent",
    "BonusEvent",
    "FringeEvent",
    "WelfareEvent",
    "check_amount",
]


@dataclass(frozen=True)
class BonusEvent:
    """One-off bonus: INPS and IRPEF (ordinary or substitute), out of the TFR.

    Attributes:
        event_date: Date the bonus is attributed to.
        amount: Gross bonus amount in EUR.  Must be >= 0.
        kind: ``"productivity_bonus"`` routes the amount through the PdR
            substitute-tax regime (L. 208/2015 art. 1 cc. 182-190).
            ``"contract_renewal"`` marks a salary increment paid under a CCNL
            renewal, for the renewal substitute-tax regime (L. 199/2025
            art. 1 c. 7).  ``"commission"`` is a sales commission
            (provvigione) of the month: pay of the period, in the TFR base
            (art. 2120 c.c.). ``"family_allowance"`` is a separately stated
            family benefit, not taxable salary. ``"bonus"`` (the default)
            applies ordinary IRPEF. ``"bilateral_income_support"`` pays an
            award approved by a bilateral fund and passed through payroll.
            The last two are not a cost of the employer, which recovers them,
            but for the family allowance of a public administration.
        agreement_signed_on: Signing date of the CCNL renewal a
            ``"contract_renewal"`` increment is paid under.  The renewal
            substitute tax applies only to renewals signed within the window
            of the regime (1 January 2024 to 31 December 2026); ``None``
            means not known: ordinary IRPEF and a provisional result.  Only
            allowed with ``kind="contract_renewal"``.
        tfr_relevant: Whether the agreement the bonus comes from puts it in
            the TFR base; ``None`` takes the CCNL, which can put in a
            productivity bonus (Logistica art. 37 c. 2) with a notice, and
            without a clause leaves it out.  Only allowed with
            ``"bonus"`` and ``"productivity_bonus"``.
        project_pay: Designate an employer-approved payment for the annual cap
            in the agreement, including eligible secretary fees.
        support_contributions_due: For bilateral income support, attest
            whether the fund award is subject to ordinary INPS contributions.
            The award is subject to ordinary IRPEF, not included in TFR.
        positive_rating_mean: For a worker selected for a contractual rating
            premium, the employer-certified mean award among positive ratings.
            ``amount`` is then the worker's individual award before any uplift.
        local_rating_premium: The certified local uplift in EUR, if it exceeds
            the mandatory minimum. ``None`` uses the contractual floor alone.

    The prior-year income and the written waiver the regimes check are
    declared once in
    :class:`~italian_payroll_engine.irpef.declaration.inputs.PriorYearTaxFacts`.
    """

    event_date: date
    amount: Decimal
    kind: Literal[
        "bonus",
        "productivity_bonus",
        "contract_renewal",
        "commission",
        "family_allowance",
        "bilateral_income_support",
    ] = "bonus"
    agreement_signed_on: date | None = None
    tfr_relevant: bool | None = None
    project_pay: bool = False
    support_contributions_due: bool | None = None
    positive_rating_mean: Decimal | None = None
    local_rating_premium: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        check_amount(self.event_date, self.amount, "BonusEvent", "bonus")
        require_bool(self.project_pay, "BonusEvent.project_pay", feature="bonus")
        require_choice(self.kind, _BONUS_KINDS, "BonusEvent.kind", feature="bonus")
        self._check_support()
        self._check_rating()
        require_date(
            self.agreement_signed_on,
            "BonusEvent.agreement_signed_on",
            feature="bonus",
            optional=True,
        )
        if self.agreement_signed_on is not None and self.kind != "contract_renewal":
            msg = (
                "BonusEvent.agreement_signed_on applies only to "
                f"kind='contract_renewal'; got kind={self.kind!r}"
            )
            raise InvalidInputError(
                msg, field="BonusEvent.agreement_signed_on", feature="bonus"
            )
        if self.tfr_relevant is None:
            return
        require_bool(self.tfr_relevant, "BonusEvent.tfr_relevant", feature="bonus")
        if self.kind not in _BONUS_KINDS[:2]:
            msg = (
                "BonusEvent.tfr_relevant applies only to the kinds 'bonus' and "
                f"'productivity_bonus'; got kind={self.kind!r}"
            )
            raise InvalidInputError(
                msg, field="BonusEvent.tfr_relevant", feature="bonus"
            )

    def _check_support(self) -> None:
        """Require the award's actual contribution treatment on fund payments.

        Raises:
            InvalidInputError: When the treatment is absent on a support award
                or present on another kind of earning.
        """
        path = "BonusEvent.support_contributions_due"
        if self.kind == "bilateral_income_support":
            require_bool(self.support_contributions_due, path, feature="bonus")
        elif self.support_contributions_due is not None:
            msg = "state the contribution treatment only for bilateral income support"
            raise InvalidInputError(msg, field=path, feature="bonus")

    def _check_rating(self) -> None:
        for name in ("positive_rating_mean", "local_rating_premium"):
            require_decimal(
                getattr(self, name),
                f"BonusEvent.{name}",
                feature="bonus",
                minimum=_ZERO,
                optional=True,
            )
        if self.positive_rating_mean is None:
            if self.local_rating_premium is None:
                return
            msg = "A local rating premium needs the mean award for positive ratings"
        elif self.kind != "bonus" or self.project_pay:
            msg = "A rating premium applies to an ordinary non-project bonus only"
        else:
            return
        raise InvalidInputError(
            msg, field="BonusEvent.positive_rating_mean", feature="bonus"
        )

    @property
    def inps_relevant(self) -> bool:
        """Whether the standard earning retains its INPS treatment."""
        return self.support_contributions_due is not False


@dataclass(frozen=True)
class FringeEvent:
    """Fringe benefit (art. 51 co. 3 TUIR).

    The annual exemption threshold is resolved by ``calculate_period`` from
    the year-level ``VariablePayRules.fringe_benefit`` policy — it is not
    carried on the event itself.  Taxability is determined cumulatively
    across all fringe events in the year (YTD + current period).

    Attributes:
        event_date: Date the benefit is attributed to.
        amount: Value of the fringe benefit in EUR.  Must be >= 0.
    """

    event_date: date
    amount: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        check_amount(self.event_date, self.amount, "FringeEvent", "fringe")


@dataclass(frozen=True)
class WelfareEvent:
    """Welfare benefit: exempt from INPS and IRPEF, no TFR accrual.

    Attributes:
        event_date: Date the benefit is attributed to.
        amount: Value of the welfare benefit in EUR.  Must be >= 0.
    """

    event_date: date
    amount: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        check_amount(self.event_date, self.amount, "WelfareEvent", "welfare")


@dataclass(frozen=True)
class BilateralFundEvent:
    """Bilateral or health fund contribution (fondi bilaterali/sanitari).

    Both employee and employer portions are expressed as gross amounts.
    The employee portion reduces net pay; the employer portion increases
    employer cost.  Under a CCNL with a Cassa Edile
    (``CCNLParameters.cassa_edile_inps_base_share``) the contribution is a
    sum paid to the Cassa: that share of both portions joins the INPS base
    and the employee portion, withheld from a pay already in it, leaves it
    in full (L. 153/1969 art. 12 c. 6: 15%).  A line the provincial Cassa leaves
    out of its 15% goes in an event of its own with ``in_cassa_edile_share``
    false: the quote di adesione contrattuale, which every Cassa document
    read leaves out, and any line the Cassa's own list omits.

    Attributes:
        event_date: Date the contribution is attributed to.
        employee_amount: Employee-side contribution in EUR.  Must be >= 0.
        employer_amount: EmployerProfile-side contribution in EUR.  Must be >= 0.
        in_cassa_edile_share: Whether the Cassa Edile share of the CCNL
            applies to the amounts; false keeps them out of the INPS base.
        fund: Code of the fund the amounts are of.  One the run pays by itself
            (a fund of the CCNL or of the provincial table, ``"sanedil"``,
            ``"quota_nazionale"``, ``"ape"``) is then left to the event;
            ``None`` when not stated.
        employer_amount_taxable: Whether the employer portion is income of the
            worker for IRPEF, as that of a provincial Cassa extra legem is
            (operai agricoli, Allegato 7: "concorre a formare il reddito del
            lavoratore").
        lost_wages: Caller-certified wage loss under a qualifying solidarity
            fund suspension. With the fund's ``_additional`` code, the run
            computes the employer rate; both supplied amounts must be zero.
    """

    event_date: date
    employee_amount: Decimal
    employer_amount: Decimal
    in_cassa_edile_share: bool = True
    fund: str | None = None
    employer_amount_taxable: bool = False
    lost_wages: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        feature = "bilateral_fund"
        if self.lost_wages is not None:
            require_decimal(
                self.lost_wages,
                "BilateralFundEvent.lost_wages",
                feature=feature,
                minimum=_ZERO,
            )
            if self.employer_amount != _ZERO or self.employee_amount != _ZERO:
                msg = (
                    "A lost-wages contribution is computed from its base, "
                    "not supplied twice"
                )
                raise InvalidInputError(
                    msg,
                    field="BilateralFundEvent.employer_amount",
                    feature=feature,
                )
        require_date(self.event_date, "BilateralFundEvent.event_date", feature=feature)
        for name in ("employee_amount", "employer_amount"):
            require_decimal(
                getattr(self, name),
                f"BilateralFundEvent.{name}",
                feature=feature,
                minimum=_ZERO,
            )
        for name in ("in_cassa_edile_share", "employer_amount_taxable"):
            path = f"BilateralFundEvent.{name}"
            require_bool(getattr(self, name), path, feature=feature)
        if self.fund is not None:
            require_code(self.fund, "BilateralFundEvent.fund", feature=feature)
