"""When a limitation waits for a publication, and what it must list."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.limitation.models import (
    AwaitedPublication,
    LimitationStatus,
    ModelLimitation,
    MonetaryImpact,
)
from italian_payroll_engine.limitation.search.models import SearchedDocument

_DUE = date(2026, 6, 30)
_AWAITED = AwaitedPublication(publication="the INPS circular", expected_by=_DUE)
_SEARCHED = SearchedDocument(
    title="the agreement", url="https://example.org", sha256="0" * 64
)


def _limitation(**changes: object) -> ModelLimitation:
    fields: dict[str, object] = {
        "id": "a_limit",
        "capability": "surtax",
        "variant": "a_limit",
        "summary": "s",
        "monetary_impact": MonetaryImpact.YES,
        "rulesets": ("ccnl",),
        "source": "module",
        "remediation": "r",
    }
    return ModelLimitation.model_validate(fields | changes)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        (
            {"awaited": _AWAITED},
            (
                "limitation a_limit: an awaiting_publication limitation, and only "
                "it, names its awaited publication"
            ),
        ),
        (
            {"covers": ("file#rule",)},
            "limitation a_limit: only an unsourced limitation covers rules",
        ),
        (
            {"status": LimitationStatus.UNSOURCED},
            (
                "limitation a_limit: an unsourced limitation lists the documents "
                "searched"
            ),
        ),
        (
            {"searched": (_SEARCHED,)},
            (
                "limitation a_limit: only an unsourced limitation lists documents "
                "searched"
            ),
        ),
    ],
)
def test_a_limitation_carries_only_the_evidence_of_its_status(
    changes: dict[str, object], message: str
) -> None:
    """The one error says which status names what."""
    with pytest.raises(ValidationError) as refused:
        _limitation(**changes)

    assert [e["msg"] for e in refused.value.errors()] == [f"Value error, {message}"]


@pytest.mark.parametrize(
    ("today", "waiting"),
    [(_DUE, True), (date(2026, 7, 1), False)],
    ids=["on-the-day", "overdue"],
)
def test_an_awaiting_limitation_waits_until_the_day_it_is_due(
    today: date, waiting: bool
) -> None:
    """Past the day it is open work again."""
    limitation = _limitation(
        status=LimitationStatus.AWAITING_PUBLICATION, awaited=_AWAITED
    )

    assert limitation.awaited_on(today) is waiting


def test_a_limitation_that_awaits_nothing_is_not_waiting() -> None:
    """An open limitation is work to do."""
    assert _limitation().awaited_on(_DUE) is False
