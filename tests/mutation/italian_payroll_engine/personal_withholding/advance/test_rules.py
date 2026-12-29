"""The recovery of an advance of the employer from the net pay.

Turismo art. 172 cc. 3-4: an INAIL advance not refunded is deducted in
installments, and whole from the pay of the end of the employment.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.personal_withholding.advance.rules import (
    advance_withheld,
    is_advance,
    settled_whole,
)
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.period.results import PeriodResult

_ADVANCE = PersonalWithholding(
    "anticipo",
    PersonalWithholdingKind.EMPLOYER_ADVANCE,
    date(2026, 1, 10),
    date(2026, 2, 1),
    Decimal(700),
    Decimal(100),
)
_GARNISHMENT = PersonalWithholding(
    "pignoramento",
    PersonalWithholdingKind.ORDINARY,
    date(2026, 3, 1),
    date(2026, 3, 1),
    Decimal(9000),
)
_END = EmploymentPeriod(date(2020, 1, 1), date(2026, 4, 30))
_TFR: dict[int, tuple[TerminationTFREvent, ...]] = {
    4: (
        TerminationTFREvent(
            date(2026, 4, 30), Decimal(1000), separate_tax_rate=Decimal("0.23")
        ),
    )
}


def _runs(
    *withholdings: PersonalWithholding,
    period: EmploymentPeriod | None = None,
    events: dict[int, tuple[TerminationTFREvent, ...]] | None = None,
) -> tuple[PeriodResult, ...]:
    return calculate_competence_year(
        year_plan(
            2026,
            "metalmeccanico-federmeccanica",
            "C3",
            personal_withholdings=withholdings,
            employment_period=period,
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    ).period_results


def _of(result: PeriodResult, withholding_id: str) -> CalculationDecision | None:
    return next(
        (
            d
            for d in result.decisions
            if d.inputs.get("withholding_id") == withholding_id
        ),
        None,
    )


def _residual(result: PeriodResult) -> list[CalculationIssue]:
    return [i for i in result.issues if i.code == "employer_advance_residual"]


def test_the_installment_is_withheld_each_month_until_the_end() -> None:
    """700 at 100 a month: February to August, none on the extra month."""
    runs = _runs(_ADVANCE)
    amounts = [getattr(_of(r, "anticipo"), "amount", None) for r in runs]
    assert amounts == [None, *[Decimal(100)] * 7, *[None] * 5]
    january, february = runs[0], runs[1]
    assert january.period_net - february.period_net >= Decimal(50)
    decision = _of(february, "anticipo")
    assert decision is not None
    assert (decision.rule, decision.inputs["residual_after"]) == (
        "cc-art1252",
        Decimal(600),
    )


def test_the_advance_takes_nothing_from_a_garnishment() -> None:
    """Notified before it, the advance comes after and leaves the fifth whole."""
    alone = _of(_runs(_GARNISHMENT)[2], "pignoramento")
    march = _runs(_ADVANCE, _GARNISHMENT)[2]
    beside = _of(march, "pignoramento")
    advance = _of(march, "anticipo")
    assert alone is not None
    assert beside is not None
    assert advance is not None
    assert alone.amount
    assert beside.amount == alone.amount
    base = beside.inputs["net_base"]
    assert isinstance(base, Decimal)
    assert advance.amount == Decimal(100)
    assert advance.inputs["legal_limit"] == base - alone.amount
    assert march.period_net == base - alone.amount - 100


def test_two_advances_share_the_net_in_the_order_of_their_day() -> None:
    """A second advance above the net takes what the first one leaves."""
    second = replace(
        _ADVANCE,
        withholding_id="prestito",
        notified_on=date(2026, 1, 11),
        total_due=Decimal(90000),
        installment=Decimal(9000),
    )
    february = _runs(second, _ADVANCE)[1]
    first, last = _of(february, "anticipo"), _of(february, "prestito")
    assert first is not None
    assert last is not None
    base = first.inputs["net_base"]
    assert isinstance(base, Decimal)
    assert (first.amount, last.amount) == (Decimal(100), base - 100)
    assert february.period_net == Decimal(0)


def test_the_end_makes_the_whole_of_it_due_when_stated() -> None:
    """April, the last month: 500 left after two installments, all withheld."""
    april = _runs(replace(_ADVANCE, whole_at_end=True), period=_END)[3]
    decision = _of(april, "anticipo")
    assert decision is not None
    assert decision.amount == Decimal(500)
    assert _residual(april) == []


@pytest.mark.parametrize(
    ("whole", "fact", "message"),
    [
        (
            None,
            "whole_at_end",
            (
                "400 of the advance anticipo is not recovered at the end of the "
                "employment: state PersonalWithholding.whole_at_end True if the "
                "CCNL or the agreement makes the whole of it due at the end "
                "(Turismo art. 172 c. 4)"
            ),
        ),
        (
            False,
            None,
            (
                "400 of the advance anticipo is not recovered at the end of the "
                "employment: recover it outside the payroll"
            ),
        ),
    ],
)
def test_the_end_withholds_the_installment_otherwise(
    *, whole: bool | None, fact: str | None, message: str
) -> None:
    """500 left: 100 withheld, 400 reported, the fact named when not stated."""
    april = _runs(replace(_ADVANCE, whole_at_end=whole), period=_END)[3]
    decision = _of(april, "anticipo")
    assert decision is not None
    assert decision.amount == Decimal(100)
    (issue,) = _residual(april)
    assert (issue.fact, issue.message) == (fact, message)
    assert (issue.status.value, issue.cause and issue.cause.value) == (
        "provisional",
        "rule" if fact is None else "fact",
    )


def test_the_tfr_settled_covers_the_whole_of_it() -> None:
    """An advance above the net pay reaches the TFR net of its tax, 770."""
    large = replace(_ADVANCE, total_due=Decimal(90000), whole_at_end=True)
    plain = _of(_runs(large, period=_END)[3], "anticipo")
    settled = _of(_runs(large, period=_END, events=_TFR)[3], "anticipo")
    assert plain is not None
    assert settled is not None
    assert plain.amount is not None
    assert plain.amount == plain.inputs["net_base"]
    assert settled.amount == plain.amount + Decimal(770)


def test_the_rules_of_the_recovery() -> None:
    """The installment, the residual and the net each cap the amount."""
    due, tfr = Decimal(500), Decimal(50)

    def withheld(left: int, residual: Decimal = due, **end: bool) -> tuple[object, ...]:
        advance = replace(_ADVANCE, whole_at_end=end.get("whole"))
        got = advance_withheld(
            advance, residual, Decimal(left), tfr, final=end.get("final", False)
        )
        return got.amount, got.limit

    assert withheld(1000) == (100, 1000)
    assert withheld(1000, Decimal(30)) == (30, 1000)
    assert withheld(60) == (60, 60)
    assert withheld(-5) == (0, 0)
    assert withheld(1000, final=True) == (100, 1000)
    assert withheld(1000, whole=True) == (100, 1000)
    assert withheld(1000, final=True, whole=True) == (500, 1050)
    assert withheld(100, final=True, whole=True) == (150, 150)
    assert withheld(-90, final=True, whole=True) == (0, 0)


def test_the_kind_and_the_end_of_an_advance() -> None:
    """Only the last run of a stated end settles it, only an advance states it."""
    assert is_advance(_ADVANCE)
    assert not is_advance(_GARNISHMENT)
    whole = replace(_ADVANCE, whole_at_end=True)
    assert settled_whole(whole, final=True)
    assert not settled_whole(whole, final=False)
    assert not settled_whole(_ADVANCE, final=True)
    with pytest.raises(InvalidInputError, match="only to an employer_advance") as err:
        replace(_GARNISHMENT, whole_at_end=False)
    assert err.value.field == "PersonalWithholding.whole_at_end"
    with pytest.raises(InvalidInputError, match="whole_at_end"):
        replace(_ADVANCE, whole_at_end="yes")  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError, match="installment"):
        replace(_ADVANCE, installment=None)
