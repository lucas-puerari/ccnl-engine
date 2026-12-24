"""Clauses of a leave a public administration pays, for the unit tests."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from ccnl_engine.absence.insured.public.models import EmployerPaidLeave, PublicLeave
from ccnl_engine.catalog.loaders import load_ccnl

__all__ = ["clause"]


def clause(leave: PublicLeave, **values: Any) -> EmployerPaidLeave:  # noqa: ANN401
    """Return a clause that pays ``leave`` whole, with ``values`` in place.

    Returns:
        The clause, with the source of one of Comparto Sanità.
    """
    work = load_ccnl("sanita-aran").work_rules
    assert work is not None
    assert work.insured_absence is not None
    source = work.insured_absence.employer_paid[0].provenance
    return EmployerPaidLeave.model_validate({
        "leave": leave,
        "share": Decimal(1),
        "provenance": source.model_dump(),
        **values,
    })
