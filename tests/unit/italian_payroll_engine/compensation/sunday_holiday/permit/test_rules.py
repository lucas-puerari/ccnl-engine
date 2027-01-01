"""The holidays the worker takes as a permit in the place of the further day.

On 1 November 2026, a Sunday, fall both Ognissanti and the celebration of 4
November (L. 54/1977 art. 1 c. 2): the codes tell them apart, the date does
not.  Cooperative sociali C1, 1,545.21 a month: a 26th is 59.43, two are
118.86.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.compensation.sunday_holiday.models import SundayHolidayPay
from italian_payroll_engine.compensation.sunday_holiday.permit.rules import permit_days
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.facts.inputs import PeriodFacts
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_SUNDAY = date(2026, 11, 1)
_SAINTS = ("11-01", _SUNDAY)
_FOURTH = ("11-04", _SUNDAY)
_OWED = [_SAINTS, _FOURTH]


def _clause(*swappable: str) -> SundayHolidayPay:
    return SundayHolidayPay(
        holidays=("11-01", "11-04"),
        permit_on_request=swappable,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )


@pytest.mark.parametrize(
    ("clause", "stated", "taken"),
    [
        (_clause("11-04"), ("11-04",), [_FOURTH]),
        (_clause("11-01", "11-04"), ("11-01",), [_SAINTS]),
        (_clause("11-01", "11-04"), ("11-04", "11-01"), [_FOURTH, _SAINTS]),
        (_clause("11-04"), (), []),
        (None, (), []),
    ],
    ids=["fourth", "saints", "both", "none-stated", "no-clause"],
)
def test_the_stated_holidays_are_taken(
    clause: SundayHolidayPay | None,
    stated: tuple[str, ...],
    taken: list[tuple[str, date]],
) -> None:
    """Only the codes stated, each with its day."""
    assert permit_days(clause, _OWED, stated) == taken


@pytest.mark.parametrize(
    ("clause", "owed", "stated", "refused", "listed"),
    [
        (_clause("11-04"), _OWED, ("11-01",), "11-01", "11-04"),
        (_clause("11-04"), _OWED, ("11-04", "11-01"), "11-01", "11-04"),
        (_clause("11-04"), [_SAINTS], ("11-04",), "11-04", "none"),
        (_clause("11-01", "11-04"), _OWED, ("06-02",), "06-02", "11-01, 11-04"),
        (_clause("11-01"), _OWED, ("06-02", "patron"), "06-02, patron", "11-01"),
        (None, _OWED, ("11-04",), "11-04", "none"),
    ],
    ids=["clause", "one-of-two", "not-owed", "lists-both", "two-refused", "no-clause"],
)
def test_another_holiday_is_refused(
    clause: SundayHolidayPay | None,
    owed: list[tuple[str, date]],
    stated: tuple[str, ...],
    refused: str,
    listed: str,
) -> None:
    """A code the CCNL does not let swap, or not owed in the run."""
    with pytest.raises(InvalidInputError) as caught:
        permit_days(clause, owed, stated)
    assert caught.value.field == "PeriodFacts.holidays_as_permit"
    assert caught.value.feature == "sunday_holiday"
    assert str(caught.value).startswith(
        f"PeriodFacts.holidays_as_permit: {refused} is not a holiday the run owes a "
        "further day for and the CCNL lets the worker take as a permit; in this "
        f"run: {listed}"
    )


def test_the_fact_is_a_tuple_of_codes_each_once() -> None:
    """A list is stored as a tuple; a wrong type or a repeated code is refused."""
    assert PeriodFacts().holidays_as_permit == ()
    listed = PeriodFacts(holidays_as_permit=["11-04", "11-01"])  # type: ignore[arg-type]
    assert listed.holidays_as_permit == ("11-04", "11-01")
    path = "PeriodFacts.holidays_as_permit"
    for wrong, field in (
        ("11-04", path),
        ((4,), f"{path}[0]"),
        (("11-04", "11-04"), path),
    ):
        with pytest.raises(InvalidInputError) as caught:
            PeriodFacts(holidays_as_permit=wrong)  # type: ignore[arg-type]
        assert caught.value.field == field
        assert caught.value.feature == "period_facts"
    with pytest.raises(InvalidInputError, match="each holiday once"):
        PeriodFacts(holidays_as_permit=("11-04", "11-04"))
