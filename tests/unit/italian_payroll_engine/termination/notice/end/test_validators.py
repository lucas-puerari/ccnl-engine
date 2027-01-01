"""The act that ends an open-ended employment, checked against it."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.termination.notice.end.validators import checked_end
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
    notice_of,
    notice_terms_of,
)

_ENDED = date(2026, 3, 31)


def _checked(
    changes: dict[str, object],
    received: date = date(2026, 3, 10),
    paid_on: date = date(2026, 3, 27),
    *,
    exempted: bool = False,
) -> date:
    terms = notice_terms_of(**changes)
    if not exempted:
        return checked_end(
            NoticeIndemnityEvent(received), terms, handler_context(terms, paid_on)
        )
    return checked_end(
        NoticeIndemnityEvent(received),
        terms,
        handler_context(terms, paid_on),
        contractual_exemption=exempted,
    )


@pytest.mark.parametrize(
    ("changes", "received", "paid_on", "field", "words", "message"),
    [
        (
            {"ended_on": None},
            date(2026, 3, 10),
            date(2026, 3, 27),
            "Employment.employment_period",
            "needs Employment.employment_period.ended_on",
            "NoticeIndemnityEvent needs Employment.employment_period.ended_on",
        ),
        (
            {"permanent": False, "fixed_term": FixedTerm()},
            date(2026, 3, 10),
            date(2026, 3, 27),
            "Employment.contract_type",
            "ends an open-ended contract only",
            "the notice of art. 2118 c.c. ends an open-ended contract only",
        ),
        (
            {},
            date(2026, 3, 10),
            date(2026, 4, 27),
            "NoticeIndemnityEvent",
            "the last day of the employment, March 2026",
            (
                "NoticeIndemnityEvent must be passed to the run of the month of "
                "the last day of the employment, March 2026"
            ),
        ),
        (
            {},
            date(2026, 4, 1),
            date(2026, 3, 27),
            "NoticeIndemnityEvent.received_on",
            "must not follow the last day",
            "NoticeIndemnityEvent.received_on must not follow the last day",
        ),
    ],
    ids=["no_end", "fixed_term", "another_month", "act_after_the_end"],
)
def test_an_act_that_does_not_fit_the_employment_is_refused(
    changes: dict[str, object],
    received: date,
    paid_on: date,
    field: str,
    words: str,
    message: str,
) -> None:
    """Each refusal names the field to correct."""
    with pytest.raises(InvalidInputError, match=words) as refused:
        _checked(changes, received, paid_on)

    assert refused.value.field == field
    assert refused.value.feature == "termination_notice"
    assert str(refused.value) == message


@pytest.mark.parametrize(
    ("changes", "exempted"),
    [
        ({}, False),
        ({"permanent": False, "regime_unknown": True}, False),
        ({"permanent": False}, True),
        (
            {
                "permanent": False,
                "level": "1",
                "rules": notice_of("universita-aran"),
                "fixed_term": FixedTerm(term_ends_on=date(2026, 6, 30)),
            },
            False,
        ),  # University CCNL art. 105(4) provides notice for fixed-term staff.
    ],
    ids=["open_ended", "regime_unknown", "certified_exemption", "fixed_term_clause"],
)
def test_the_last_day_is_returned(changes: dict[str, object], exempted: bool) -> None:
    """An act on the last day of the employment is in time."""
    assert _checked(changes, _ENDED, exempted=exempted) == _ENDED
