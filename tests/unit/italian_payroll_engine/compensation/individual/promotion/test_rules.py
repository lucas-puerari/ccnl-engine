"""Direct checks of the individual amounts a promotion can absorb once."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.promotion.rules import (
    _overlap,
    _promotion,
    absorb_promotion,
)
from italian_payroll_engine.inputs import (
    IndividualElement,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)

_CCNL = load_ccnl("sanita-privata-aiop-aris")
_DAY = date(2026, 4, 1)
_PRIME = date(2026, 3, 1)


def _credit(day: date, former: str) -> SeniorityFact:
    """Record the previous grade of the worker.

    Returns:
        The seniority with its latest promotion attached.
    """
    return SeniorityFact(
        240,
        _DAY,
        SenioritySource.EMPLOYER_RECORDS,
        promotion=SeniorityPromotion(day, former),
    )


def test_grade_change_needs_a_price_for_each_grade_on_the_move_day() -> None:
    """Later moves and unsourced historical grades cannot absorb current pay."""
    level = _CCNL.level_by_code("D1")
    assert _promotion(_CCNL, level, None, _DAY) is None
    assert _promotion(_CCNL, level, _credit(date(2026, 5, 1), "D"), _DAY) is None
    assert _promotion(_CCNL, level, _credit(date(2020, 1, 1), "D"), _DAY) is None
    assert _promotion(_CCNL, level, _credit(_DAY, "D"), _DAY) == (
        _DAY,
        Decimal("69.07"),
    )
    automatic = _CCNL.level_by_code("D").model_copy(
        update={"transition_to": "D1", "transition_by": _PRIME}
    )
    assert _promotion(_CCNL, automatic, None, _DAY) == (_PRIME, Decimal("69.07"))
    assert _promotion(_CCNL, level, _credit(_DAY, "D2"), _DAY) == (_DAY, Decimal(0))


def test_grade_change_cannot_use_an_unpriced_destination() -> None:
    """The known former grade is insufficient until the destination is priced."""
    level = _CCNL.level_by_code("D1").model_copy(
        update={
            "base_salary": TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=_PRIME,
                        valid_until=_DAY,
                        gap_kind=SalaryGapKind.UNKNOWN,
                    ),
                    ValidityPeriod(
                        valid_from=_DAY, valid_until=None, value=Decimal("2022.94")
                    ),
                )
            ),
        }
    )
    assert _promotion(_CCNL, level, _credit(_PRIME, "D"), _DAY) is None
    assert _promotion(_CCNL, level, _credit(_DAY, "D"), _DAY) == (
        _DAY,
        Decimal("69.07"),
    )


@pytest.mark.parametrize("day", [date.min, date(2020, 7, 1), date(2020, 7, 2)])
def test_a_single_tranche_has_no_renewal_overlap(day: date) -> None:
    """Neither the first day of a table nor the next introduces a second rate."""
    assert _overlap(
        _CCNL.level_by_code("D"), _CCNL.level_by_code("D1"), day
    ) == Decimal(0)


def test_a_recorded_move_without_a_renewal_uses_the_whole_promotion_rise() -> None:
    """The hospital's single table tranche leaves the entire 69.07 available."""
    cash = IndividualElement("superminimo", Decimal(100), as_of=_PRIME)
    assert absorb_promotion(
        _CCNL,
        _CCNL.level_by_code("D1"),
        (cash,),
        {cash.code: cash.monthly},
        _DAY,
        _credit(_DAY, "D"),
        ordinary_pricing=lambda *_: pytest.fail("there is no renewal to reprice"),
    ) == {cash.code: Decimal("30.93")}


def test_an_automatic_passage_prices_ordinary_pay_on_the_former_grade() -> None:
    """A D to D1 passage takes precedence over a recorded move from C."""
    level = _CCNL.level_by_code("D").model_copy(
        update={
            "transition_to": "D1",
            "transition_by": _DAY,
        }
    )
    cash = IndividualElement("superminimo", Decimal(100), as_of=_PRIME)
    assert absorb_promotion(
        _CCNL,
        level,
        (cash,),
        {cash.code: cash.monthly},
        _DAY,
        _credit(_DAY, "C"),
        ordinary_pricing=lambda *_: pytest.fail("ordinary pay used the former grade"),
    ) == {cash.code: Decimal("30.93")}


def test_absorption_ignores_undated_and_other_current_elements() -> None:
    """The limit affects only the named, dated elements in force before the move."""
    elements = (
        IndividualElement("higher_duties_monthly", Decimal(30), as_of=_PRIME),
        IndividualElement("superminimo", Decimal(60)),
        IndividualElement("frozen_ria", Decimal(50), as_of=_PRIME),
    )
    amounts = {element.code: element.monthly for element in elements}
    level = _CCNL.level_by_code("D1")
    assert absorb_promotion(
        _CCNL, level, elements, amounts, _DAY, _credit(_DAY, "D")
    ) == {
        "higher_duties_monthly": Decimal(0),
        "superminimo": Decimal(60),
        "frozen_ria": Decimal(50),
    }
    assert absorb_promotion(_CCNL, level, elements, amounts, _DAY, None) is amounts
    params = _CCNL.parameters.model_copy(update={"promotion_absorption": None})
    ordinary = _CCNL.model_copy(update={"parameters": params})
    assert absorb_promotion(ordinary, level, elements, amounts, _DAY, None) is amounts


@pytest.mark.parametrize(
    ("day_stated", "amounts"),
    [
        (_PRIME, ("0.00", "0.00", "0.01")),
        (_DAY, ("0.00", "0.00", "20.08")),
    ],
)
def test_shared_budget_preserves_deferred_pay_in_priority_order(
    day_stated: date, amounts: tuple[str, ...]
) -> None:
    """Apply 69.07 once, to ordinary cash first and then non-TFR pay."""
    extra = IndividualElement("superminimo", Decimal("20.08"), as_of=day_stated)
    cash = IndividualElement(
        "higher_duties_monthly", Decimal(30), as_of=_PRIME, extra_months=False
    )
    deferred = IndividualElement(
        "tfr_exempt", Decimal(19), as_of=_PRIME, tfr_relevant=False
    )
    policy = _CCNL.parameters.promotion_absorption
    assert policy is not None
    ccnl = _CCNL.model_copy(
        update={
            "parameters": _CCNL.parameters.model_copy(
                update={
                    "promotion_absorption": policy.model_copy(
                        update={"codes": policy.codes | {deferred.code}}
                    )
                }
            )
        }
    )
    elements = (extra, cash, deferred)
    settled = absorb_promotion(
        ccnl,
        _CCNL.level_by_code("D1"),
        elements,
        {e.code: e.monthly for e in elements},
        _DAY,
        _credit(_DAY, "D"),
    )
    assert settled == dict(
        zip((cash.code, deferred.code, extra.code), map(Decimal, amounts), strict=True)
    )
