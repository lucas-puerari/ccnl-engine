"""The facts of a work injury: which are refused and under which field."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any, cast

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind

_FIRST, _LAST = date(2026, 3, 3), date(2026, 3, 20)
_DAYS = "WorkInjuryEvent.direct_fund_days_by_year"


def _event(**facts: object) -> WorkInjuryEvent:
    values: dict[str, Any] = {"injury_on": _FIRST, "ended_on": _LAST, **facts}
    return WorkInjuryEvent(**values)


@pytest.mark.parametrize(
    ("facts", "field"),
    [
        ({"direct_fund_payment": "x"}, "WorkInjuryEvent.direct_fund_payment"),
        ({"direct_fund_days_by_year": []}, _DAYS),
        ({"direct_fund_days_by_year": {0: 1}}, _DAYS),
        ({"direct_fund_days_by_year": {2026: -1}}, f"{_DAYS}[2026]"),
        (
            {"prior_average_net_monthly_pay": Decimal(-1)},
            "WorkInjuryEvent.prior_average_net_monthly_pay",
        ),
        ({"injury_on": "2026-03-03"}, "WorkInjuryEvent.injury_on"),
        ({"inail_recognized": 1}, "WorkInjuryEvent.inail_recognized"),
    ],
)
def test_a_bad_fact_is_refused_by_name(facts: dict[str, object], field: str) -> None:
    """The error names the field and the feature of the injury."""
    with pytest.raises(InvalidInputError) as error:
        _event(**facts)
    assert (error.value.field, error.value.feature) == (field, "workplace_injury")


def test_the_least_counts_are_accepted() -> None:
    """Year 1, no day paid by the fund and no earlier day of any kind."""
    event = _event(
        direct_fund_days_by_year={1: 0},
        disease_days_before=0,
        top_up_days_in_year=0,
        continuous_work_days_before=0,
    )
    assert event.direct_fund_days_by_year == {1: 0}


def test_a_diagnosis_given_as_text_is_parsed() -> None:
    """The value of the enum becomes its member."""
    kind = next(iter(SeriousIllnessKind))
    event = _event(serious_illness_kind=cast("SeriousIllnessKind", kind.value))
    assert event.serious_illness_kind is kind
