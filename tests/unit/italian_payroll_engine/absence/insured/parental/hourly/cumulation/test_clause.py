"""The CCNL rule on the parental leave by the hour.

INPS circ. 152/2015 par. 2.1: the general criterion of art. 32 c. 1-ter
D.Lgs. 151/2001 applies "in assenza di una contrattazione collettiva che
disciplini compiutamente il congedo parentale su base oraria", and with it
the leave by the hour "non può essere fruito nei medesimi giorni in cui il
genitore fruisce di riposi giornalieri per allattamento".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.parental.hourly.handlers import (
    _day_hours,
    _hourly_conditions,
)
from italian_payroll_engine.absence.insured.parental.hourly.models import (
    ParentalHourlyClause,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from tests.integration.italian_payroll_engine.absence.insured.parental.hourly.test_handlers import (  # noqa: E501
    _leave,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_RECORD = RuleProvenance(status=ProvenanceStatus.MISSING)
_CRITERION_NOTICE = "parental_hourly_general_criterion"


@pytest.mark.parametrize(
    ("clause", "day", "own"),
    [
        (ParentalHourlyClause(provenance=_RECORD), date(2026, 3, 2), False),
        (
            ParentalHourlyClause(day_hours=Decimal(6), provenance=_RECORD),
            date(2026, 3, 2),
            True,
        ),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6),
                effective_from=date(2026, 8, 7),
                provenance=_RECORD,
            ),
            date(2026, 8, 6),
            False,
        ),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6),
                effective_from=date(2026, 8, 7),
                provenance=_RECORD,
            ),
            date(2026, 8, 7),
            True,
        ),
    ],
)
def test_the_hours_of_the_ccnl_apply_from_their_date(
    clause: ParentalHourlyClause, day: date, own: bool
) -> None:
    """No hours set, or before the clause: the general criterion."""
    assert clause.sets_hours_on(day) is own


def test_an_unrecorded_ccnl_explains_the_used_criterion() -> None:
    """An absent rule gives a notice, independent of the income threshold."""
    limitations, (notice,) = _hourly_conditions(None, unpublished=False)
    assert not limitations
    assert notice.code == _CRITERION_NOTICE
    assert not notice.blocks
    assert "general criterion" in notice.message
    recorded = ParentalHourlyClause(provenance=_RECORD)
    assert _hourly_conditions(recorded, unpublished=True) == (
        ("parental_income_condition",),
        (),
    )


@pytest.mark.parametrize(
    ("clause", "part_time", "hours"),
    [
        (None, None, None),
        (ParentalHourlyClause(provenance=_RECORD), None, None),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6),
                effective_from=date(2026, 3, 3),
                provenance=_RECORD,
            ),
            None,
            None,
        ),
        (
            ParentalHourlyClause(day_hours=Decimal(6), provenance=_RECORD),
            None,
            Decimal(6),
        ),
        (
            ParentalHourlyClause(day_hours=Decimal(6), provenance=_RECORD),
            Decimal("0.5"),
            Decimal(6),
        ),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6), part_time_scaled=True, provenance=_RECORD
            ),
            Decimal("0.5"),
            Decimal(3),
        ),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6), part_time_scaled=True, provenance=_RECORD
            ),
            None,
            Decimal(6),
        ),
    ],
)
def test_the_hours_of_a_day_of_leave(
    clause: ParentalHourlyClause | None,
    part_time: Decimal | None,
    hours: Decimal | None,
) -> None:
    """In force on the first day, 2 March; scaled for a part time if the CCNL says."""
    terms = SimpleNamespace(hourly_clause=clause, part_time=part_time)
    assert _day_hours(_leave(2, 3), cast("InsuredTerms", terms)) == hours


@pytest.mark.parametrize(
    ("clause", "day", "criterion"),
    [
        (ParentalHourlyClause(provenance=_RECORD), date(2026, 3, 2), True),
        (
            ParentalHourlyClause(regulated=True, provenance=_RECORD),
            date(2026, 3, 2),
            False,
        ),
        (
            ParentalHourlyClause(day_hours=Decimal(6), provenance=_RECORD),
            date(2026, 3, 2),
            False,
        ),
        (
            ParentalHourlyClause(
                regulated=True, effective_from=date(2026, 3, 3), provenance=_RECORD
            ),
            date(2026, 3, 2),
            True,
        ),
        (
            ParentalHourlyClause(
                regulated=True, effective_from=date(2026, 3, 3), provenance=_RECORD
            ),
            date(2026, 3, 3),
            False,
        ),
    ],
)
def test_the_criterion_applies_without_regulation(
    clause: ParentalHourlyClause, day: date, criterion: bool
) -> None:
    """Art. 32 c. 1-ter: "In caso di mancata regolamentazione [...] delle modalità"."""
    assert clause.criterion_on(day) is criterion


def test_the_hours_of_a_month_are_hours_of_the_ccnl() -> None:
    """174 hours a month: no general criterion, and not beside a day's own."""
    clause = ParentalHourlyClause(month_hours=Decimal(174), provenance=_RECORD)
    assert clause.sets_hours_on(date(2026, 3, 2))
    assert not clause.criterion_on(date(2026, 3, 2))
    with pytest.raises(ValueError, match="a day of leave or of a month of it"):
        ParentalHourlyClause(
            month_hours=Decimal(174), day_hours=Decimal(6), provenance=_RECORD
        )


def test_a_regulated_ccnl_takes_the_average_day() -> None:
    """No hours of its own: a day of leave is the average daily hours."""
    terms = SimpleNamespace(
        hourly_clause=ParentalHourlyClause(regulated=True, provenance=_RECORD),
        part_time=Decimal("0.5"),
    )
    assert _day_hours(_leave(2, 3), cast("InsuredTerms", terms)) == Decimal(8)
