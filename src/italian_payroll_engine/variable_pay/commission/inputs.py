"""The commission facts a caller states for one run."""

from __future__ import annotations

from dataclasses import dataclass, fields
from decimal import Decimal

from italian_payroll_engine.validators import require_decimal

__all__ = ["CommissionFacts"]

_FEATURE = "sales_commission"


@dataclass(frozen=True)
class CommissionFacts:
    """What a run of a worker paid by commission needs beyond the month's sales.

    State the object in every run of a worker paid by commission, with zero
    for an average there is not: a commission of an earlier month is not seen,
    and a run without the object and without commissions of its own pays the
    institutes on the fixed pay alone, with no warning.  Stating it says the
    worker is paid by commission.  Each average is
    a monthly amount named by the window its clause counts on, and one never
    stands in for another: a run that needs an average not stated pays the
    fixed part only and has a ``missing_fact`` blocker naming the field.  Zero
    states that there is none.

    Attributes:
        fixed_part: Monthly fixed part, full time, agreed in writing
            (Commercio art. 221); it replaces the paga base of the level, and
            a regular run tops it and the commissions of the month up to the
            CCNL minimum.
        twelve_month_average: Average of the twelve months before, or of the shorter
            service: the quattordicesima (Commercio art. 225), the sickness,
            injury, maternity and gender-violence leave, the paid permits, the
            holidays on a Sunday and the residual leave; every institute of an
            operatore di vendita (protocol art. 15).
        flat_mission_monthly: Monthly equivalent of flat mission payments
            (ABI art. 51 c. 4, for the cohort in service in November 1999).
        year_average: Average of the current year, or of the shorter service:
            the tredicesima (art. 224).
        leave_amount: Commissions due for the ferie taken in the run, whole
            (art. 164): the average of the colleagues of the shop or
            department, the worker's own when alone or when all are on leave,
            the share of a substitute from outside.
        notice_average: Average of the last three years, or of the shorter
            service: the indemnity in place of the notice (art. 2121 c.c.).
            Where the CCNL has the clause ``notice_variable_average`` (Sanità
            privata art. 72) any worker may have one, a twelfth of the yearly
            awards and a month of the daily allowances of a continuous kind:
            stating it alone does not make the worker one paid by commission.
        half_year_average: Average of the last calendar half-year: the hour
            and the premium of the overtime (art. 152) and of the
            supplementary work (art. 96), the premium of the night (art. 154).
    """

    fixed_part: Decimal | None = None
    twelve_month_average: Decimal | None = None
    flat_mission_monthly: Decimal | None = None
    year_average: Decimal | None = None
    leave_amount: Decimal | None = None
    notice_average: Decimal | None = None
    half_year_average: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        for field in fields(self):
            require_decimal(
                getattr(self, field.name),
                f"CommissionFacts.{field.name}",
                feature=_FEATURE,
                minimum=Decimal(0),
                optional=True,
            )
