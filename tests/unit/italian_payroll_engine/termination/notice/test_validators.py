"""Checks for the keys of notice ladders."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.validators import ladders


def test_generic_band_joins_the_named_category_in_its_own_hire_cohort() -> None:
    """The generic band joins the named ladder, with the undated start first."""
    cause = TerminationCause.DISMISSAL
    category = WorkerCategory.OPERAIO
    last_earlier_hire = date(2024, 12, 31)
    first_later_hire = date(2025, 1, 1)
    earlier = NoticeBand(
        levels=("A",), causes=(cause,), days=15, hired_until=last_earlier_hire
    )
    later = NoticeBand(
        levels=("A",),
        causes=(cause,),
        days=30,
        categories=(category,),
        hired_from=first_later_hire,
    )

    assert ladders((later, earlier)) == [
        (
            "A",
            cause,
            category,
            (None, last_earlier_hire),
            (),
            (),
            (None, None),
            (None, None),
        ),
        (
            "A",
            cause,
            category,
            (first_later_hire, None),
            (),
            (),
            (None, None),
            (None, None),
        ),
    ]
