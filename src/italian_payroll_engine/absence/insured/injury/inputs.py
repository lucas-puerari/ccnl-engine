"""The absence of a worker injured at work.

Pass the same event to every regular run whose month it touches: each run
pays the days of its month within the employment.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal

from italian_payroll_engine.absence.insured.inputs import clip
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.validators import (
    parse_enum,
    require_bool,
    require_date,
    require_decimal,
    require_int,
)

__all__ = ["WorkInjuryEvent"]

_INJURY = "workplace_injury"
_ZERO = Decimal(0)
_WAGES = "WorkInjuryEvent.contractual_wage_by_year"


def _check_wages(wages: object) -> None:
    """Reject daily wages that are not amounts by year.

    Raises:
        InvalidInputError: When ``wages`` is no dict of a year to an amount
            above zero, or is empty.
    """
    if wages is None:
        return
    if not isinstance(wages, dict) or not wages:
        msg = f"{_WAGES} must map a year to a daily wage"
        raise InvalidInputError(msg, field=_WAGES, feature=_INJURY)
    for year, wage in wages.items():
        require_int(year, _WAGES, feature=_INJURY, minimum=1)
        require_decimal(wage, f"{_WAGES}[{year}]", feature=_INJURY, positive=True)


def _check_fund_facts(payment: object, days: object) -> None:
    """Reject unknown fund decisions and invalid annual day counts.

    Raises:
        InvalidInputError: When a decision or count is not valid.
    """
    if payment is not None and (
        not isinstance(payment, str) or payment not in {"ordinary", "surgery", "none"}
    ):
        field = "WorkInjuryEvent.direct_fund_payment"
        msg = "Invalid direct fund payment"
        raise InvalidInputError(msg, field=field, feature=_INJURY)
    if days is None:
        return
    field = "WorkInjuryEvent.direct_fund_days_by_year"
    if not isinstance(days, dict):
        msg = "Expected counts by year"
        raise InvalidInputError(msg, field=field, feature=_INJURY)
    for year, count in days.items():
        require_int(year, field, feature=_INJURY, minimum=1)
        require_int(count, f"{field}[{year}]", feature=_INJURY, minimum=0)


@dataclass(frozen=True, slots=True)
class WorkInjuryEvent:
    """A temporary absolute inability after a work injury.

    Attributes:
        injury_on: Day of the injury, paid in full by the employer.
        ended_on: Last day of the inability.
        inail_extra_months_pay: Daily pay of the 13th and the further extra
            months in the INAIL base; ``None`` for a twelfth of it each.
        inail_ferie_pay: Daily pay of the ferie in it (a notice if withheld).
        unjustified_absence_hours_before: Hours of unjustified absence in the
            calendar month before, for a CCNL that cuts its pay for them.
        disease_days_before: For an occupational disease (its first
            day is ``injury_on``), the days of the earlier ones in the same
            twelve months, 0 for none; ``None`` for an injury.
        contractual_wage_by_year: Reference daily wage for each year of the
            inability. This is the February contractual wage where applicable,
            or the ministerial conventional wage where required by the clause.
        continuous_work_days_before: Certified consecutive days worked with
            the same employer before the injury.
        top_up_days_in_year: Days of the year of the injury the CCNL has already
            topped up for earlier injuries, read for a fixed-term worker it tops
            up for some days a year (art. 62: 45); ``None`` when not stated.

        prior_average_net_monthly_pay: Average eligible monthly pay before
            the injury, net of employee contributions, for a CCNL that
            measures its top-up on that period. Omit for current ordinary pay.
        serious_illness_kind: Certified diagnosis for a contractual comporto
            extension. This does not change the INAIL indemnity.
        insurer_net_daily_pay: Certified event-month net daily insurer basis,
            including daily twelfths of the additional months.
        direct_fund_payment: Confirmed direct payment with the ordinary or
            surgical limit, explicit non-payment, or unstated.
        direct_fund_days_by_year: Days already paid by the fund for other
            injuries by calendar year; unlisted years have no earlier days.
        inail_recognized: Whether INAIL recognised the injury.  ``False``: it pays
            no indemnity, and the employer no top-up where the CCNL ties it to
            the indemnity; ``None`` keeps the indemnity.

    Raises:
        InvalidInputError: When a field is not of its type or the inability
            ends before the injury.
    """

    injury_on: date
    ended_on: date
    inail_extra_months_pay: Decimal | None = None
    inail_ferie_pay: Decimal | None = None
    unjustified_absence_hours_before: Decimal | None = None
    disease_days_before: int | None = None
    contractual_wage_by_year: dict[int, Decimal] | None = None
    top_up_days_in_year: int | None = None
    serious_illness_kind: SeriousIllnessKind | None = None
    prior_average_net_monthly_pay: Decimal | None = None
    direct_fund_payment: Literal["ordinary", "surgery", "none"] | None = None
    direct_fund_days_by_year: dict[int, int] | None = None
    insurer_net_daily_pay: Decimal | None = None
    continuous_work_days_before: int | None = None
    inail_recognized: bool | None = None

    def __post_init__(self) -> None:  # noqa: D105
        for name in (
            "inail_extra_months_pay",
            "inail_ferie_pay",
            "unjustified_absence_hours_before",
            "prior_average_net_monthly_pay",
            "insurer_net_daily_pay",
        ):
            path, value = f"WorkInjuryEvent.{name}", getattr(self, name)
            require_decimal(value, path, feature=_INJURY, minimum=_ZERO, optional=True)
        for name in (
            "disease_days_before",
            "top_up_days_in_year",
            "continuous_work_days_before",
        ):
            path, count = f"WorkInjuryEvent.{name}", getattr(self, name)
            require_int(count, path, feature=_INJURY, minimum=0, optional=True)
        if self.inail_recognized is not None:
            path = "WorkInjuryEvent.inail_recognized"
            require_bool(self.inail_recognized, path, feature=_INJURY)
        _check_wages(self.contractual_wage_by_year)
        _check_fund_facts(self.direct_fund_payment, self.direct_fund_days_by_year)
        if self.serious_illness_kind is not None:
            kind = parse_enum(
                self.serious_illness_kind,
                SeriousIllnessKind,
                "WorkInjuryEvent.serious_illness_kind",
                feature=_INJURY,
            )
            object.__setattr__(self, "serious_illness_kind", kind)
        for name in ("injury_on", "ended_on"):
            path = f"WorkInjuryEvent.{name}"
            require_date(getattr(self, name), path, feature=_INJURY)
        if self.ended_on < self.injury_on:
            field = "WorkInjuryEvent.ended_on"
            msg = f"{field} must not precede injury_on"
            raise InvalidInputError(msg, field=field, feature=_INJURY)

    @property
    def event_date(self) -> date:
        """Day of the injury."""
        return self.injury_on

    def within(self, first: date, last: date) -> tuple[date, date] | None:
        """Return the days of the inability within ``first``-``last``.

        Returns:
            The first and last day in common, the injury day included,
            ``None`` when none.
        """
        return clip(self.injury_on, self.ended_on, (first, last))
