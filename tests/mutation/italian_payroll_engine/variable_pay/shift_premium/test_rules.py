"""The average shift premiums of the tredicesima, in the chains of a run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.commission.rules import with_commission
from italian_payroll_engine.variable_pay.shift_premium.rules import (
    SHIFT_PREMIUMS,
    holds_shift_premiums,
    monthly_shift_average,
    shift_average_outside_tfr,
    thirteenth_shift_average,
    with_shift_average,
)
from italian_payroll_engine.working_time.tfr.models import SupplementTfr
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_unimatica_shift_premiums_text as text,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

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


def test_the_allowance_of_the_average() -> None:
    """Its own code, whole for a part time and an apprentice; nothing for zero."""
    ((allowance, amount),) = with_shift_average(_CHAIN, Decimal(80), _CCNL).allowances

    assert amount == Decimal(80)
    assert (allowance.code, allowance.description) == (
        SHIFT_PREMIUMS,
        "average shift premiums of the year (tredicesima)",
    )
    assert SHIFT_PREMIUMS == "shift_premium_average"
    assert allowance.monthly.value_at(date(2026, 12, 1)) == Decimal(80)
    assert allowance.part_time_proportionable is False
    assert allowance.apprenticeship_pct_relevant is False
    assert allowance.tfr_relevant is True
    assert with_shift_average(_CHAIN, Decimal(0), _CCNL) is _CHAIN


def _with_premiums(tfr: SupplementTfr | None) -> CCNL:
    """Return the CCNL with its rule on the premiums in the TFR, or without one.

    Returns:
        A copy of the bundled agreement.
    """
    work = present(_CCNL.work_rules)
    rule = present(work.supplement_tfr)
    stated = None if tfr is None else rule.model_copy(update={"premiums": tfr})
    return _CCNL.model_copy(
        update={"work_rules": work.model_copy(update={"supplement_tfr": stated})}
    )


@pytest.mark.parametrize(
    ("tfr", "outside"),
    [
        (SupplementTfr.EXCLUDED, "80.5"),
        (SupplementTfr.IF_REGULAR, "0"),
        (SupplementTfr.INCLUDED, "0"),
        (None, "0"),
    ],
)
def test_the_average_is_out_of_the_tfr_with_the_premiums(
    tfr: SupplementTfr | None, outside: str
) -> None:
    """As the supplements of the CCNL; in without a rule."""
    ccnl = _with_premiums(tfr)
    ((allowance, _),) = with_shift_average(_CHAIN, Decimal(80), ccnl).allowances

    assert shift_average_outside_tfr(ccnl, _request("80.5")) == Decimal(outside)
    assert allowance.tfr_relevant is (outside == "0")


def test_a_ccnl_without_work_rules_leaves_nothing_out() -> None:
    """There is no premium to leave out."""
    ccnl = _CCNL.model_copy(update={"work_rules": None})

    assert shift_average_outside_tfr(ccnl, _request(None)) == 0
    ((allowance, _),) = with_shift_average(_CHAIN, Decimal(80), ccnl).allowances
    assert allowance.tfr_relevant is True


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


@pytest.mark.parametrize(("away", "paid"), text.FIVE_DAYS)
def test_five_days_away_enter_the_tfr_once(away: WorkEvent, paid: str) -> None:
    """260 a month: 60.00 more in the base of the five absences."""
    text.test_the_days_away_enter_the_tfr_base_once(away, paid, IMPIEGATO)
