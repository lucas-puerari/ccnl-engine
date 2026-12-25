"""The average shift premiums of the tredicesima, in the chains of a run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.run.models import RunKind
from ccnl_engine.variable_pay.commission.rules import with_commission
from ccnl_engine.variable_pay.reflection.services import run_absence_tfr
from ccnl_engine.variable_pay.shift_premium.rules import (
    SHIFT_PREMIUMS,
    absence_shift_tfr,
    holds_shift_premiums,
    monthly_shift_average,
    thirteenth_shift_average,
    with_shift_average,
)
from tests.knowledge.ccnl_engine.federmeccanica_cases import IMPIEGATO
from tests.knowledge.ccnl_engine.variable_pay import (
    test_unimatica_shift_premiums_text as text,
)

if TYPE_CHECKING:
    from ccnl_engine.events import WorkEvent
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("informatica-pmi-unimatica")
_OTHER = load_ccnl("metalmeccanico-federmeccanica")
_CHAIN = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())


def _request(average: str | None) -> PeriodCalculationRequest:
    stated = None if average is None else Decimal(average)
    return cast(
        "PeriodCalculationRequest", SimpleNamespace(shift_premium_average=stated)
    )


def test_the_clause_is_that_of_the_ccnl() -> None:
    """A CCNL without work rules or without the clause has none."""
    assert holds_shift_premiums(_CCNL) is True
    assert holds_shift_premiums(_OTHER) is False
    assert holds_shift_premiums(_CCNL.model_copy(update={"work_rules": None})) is False


def test_only_the_tredicesima_holds_it() -> None:
    """Zero in the other runs, and when it is not stated by any CCNL."""
    assert thirteenth_shift_average(_CCNL, _request("80.5"), "thirteenth") == Decimal(
        "80.5"
    )
    for kind in ("fourteenth", "regular", "termination"):
        assert thirteenth_shift_average(_CCNL, _request("80.5"), kind) == 0
    for ccnl in (_CCNL, _OTHER):
        assert thirteenth_shift_average(ccnl, _request(None), "thirteenth") == 0


@pytest.mark.parametrize("kind", ["thirteenth", "regular"])
def test_another_ccnl_rejects_it(kind: str) -> None:
    """In any run, a zero too."""
    with pytest.raises(InvalidInputError) as raised:
        thirteenth_shift_average(_OTHER, _request("0"), kind)

    assert str(raised.value) == (
        "metalmeccanico-federmeccanica has no clause that puts the average premium of "
        "the shifts in the tredicesima and the other institutes"
    )
    assert raised.value.field == "PeriodFacts.shift_premium_average"
    assert raised.value.feature == "extra_month"


def test_the_month_holds_it() -> None:
    """What an absence or the notice adds; nothing when it is not stated."""
    assert monthly_shift_average(_CCNL, _request("80.5")) == Decimal("80.5")
    assert monthly_shift_average(_CCNL, _request(None)) == 0
    assert monthly_shift_average(_OTHER, _request(None)) == 0


@pytest.mark.parametrize(
    ("average", "first", "last", "expected"),
    [
        ("80.5", 9, 14, "15.48"),
        ("80.5", 1, 30, "80.50"),
        ("0", 1, 30, "0"),
        (None, 1, 30, "0"),
    ],
)
def test_the_tfr_of_the_days_away(
    average: str | None, first: int, last: int, expected: str
) -> None:
    """80.50 over 26 for each of 9 to 13 June, the 14th a Sunday; a month is 26."""
    request = _request(average)
    request.events = (WorkInjuryEvent(date(2026, 6, first), date(2026, 6, last)),)  # type: ignore[misc]

    assert absence_shift_tfr(_CCNL, request, date(2026, 6, 30)) == Decimal(expected)
    assert absence_shift_tfr(_CCNL, request, date(2026, 7, 31)) == 0


def test_the_allowance_of_the_average() -> None:
    """Its own code, whole for a part time and an apprentice; nothing for zero."""
    ((allowance, amount),) = with_shift_average(_CHAIN, Decimal(80)).allowances

    assert amount == Decimal(80)
    assert (allowance.code, allowance.description) == (
        SHIFT_PREMIUMS,
        "average shift premiums of the year (tredicesima)",
    )
    assert SHIFT_PREMIUMS == "shift_premium_average"
    assert allowance.monthly.value_at(date(2026, 12, 1)) == Decimal(80)
    assert allowance.part_time_proportionable is False
    assert allowance.apprenticeship_pct_relevant is False
    assert with_shift_average(_CHAIN, Decimal(0)) is _CHAIN


def test_the_commissions_keep_their_own_code() -> None:
    """The same chain without a code and a description."""
    ((allowance, _),) = with_commission(_CHAIN, Decimal(80)).allowances

    assert allowance.code == "commission_average"
    assert allowance.description == "average commissions (istituti riflessi)"


def test_the_runs_that_pay_it() -> None:
    """On the text of the clauses, whole runs."""
    text.test_the_thirteenth_holds_the_average_of_the_year(IMPIEGATO)
    text.test_the_end_of_the_employment_pays_the_twelfths()
    text.test_a_month_of_work_pays_the_shifts_as_such()
    text.test_a_holiday_on_a_sunday_holds_the_average()
    text.test_the_residual_leave_holds_the_average()
    text.test_the_notice_holds_the_average(IMPIEGATO, "3732.35", "310.96")


@pytest.mark.parametrize(
    ("away", "more"), [*zip(text.AWAY, ("191.36", "185.48", "191.36"), strict=True)]
)
def test_an_absence_pays_it(away: WorkEvent, more: str) -> None:
    """The sickness, the injury and the maternity, with their TFR."""
    text.test_an_absence_is_paid_on_the_average(away, more, IMPIEGATO)


def test_the_tfr_of_the_absence_is_of_the_regular_run() -> None:
    """An extra month with an absence of its month adds nothing for it."""
    contract = SimpleNamespace(
        ccnl=_CCNL, tctx=SimpleNamespace(competence=date(2026, 12, 31))
    )
    request = _request("80.5")
    request.events = (WorkInjuryEvent(date(2026, 12, 1), date(2026, 12, 31)),)  # type: ignore[misc]

    def tfr(kind: RunKind) -> Decimal:
        ctx = SimpleNamespace(run_kind=kind, contract=contract, request=request)
        return run_absence_tfr(cast("RunContext", ctx))

    assert tfr(RunKind.REGULAR) == Decimal("80.50")
    assert tfr(RunKind.THIRTEENTH) == 0
