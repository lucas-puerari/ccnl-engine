"""Daily validity and precedence of employer supplement rates."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.second_level.inputs import SecondLevelAgreement
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
)
from italian_payroll_engine.working_time.supplement.employer.rules import (
    _without,
    with_second_level_rates,
)
from italian_payroll_engine.working_time.supplement.models import SupplementWork

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_COMPETENCE = date(2026, 3, 11)


def _night_rate(
    amount: int,
    first: date,
    last: date | None = None,
    *,
    levels: tuple[str, ...] = (),
) -> SecondLevelRate:
    return SecondLevelRate(
        work=SupplementWork.NIGHT,
        rate=Decimal(amount),
        unit=RateUnit.PER_HOUR,
        agreement=SecondLevelAgreement.COMPANY,
        valid_from=first,
        valid_until=last,
        levels=levels,
    )


def _night_values(ccnl: CCNL, day: date) -> list[Decimal]:
    work = ccnl.work_rules
    assert work is not None
    supplements = work.time_supplements
    assert supplements is not None
    return [
        period.value
        for band in supplements.supplement_bands
        if band.work is SupplementWork.NIGHT
        if (period := band.rate.period_at(day)) is not None and period.value is not None
    ]


def test_removing_an_existing_period_keeps_both_adjacent_periods() -> None:
    """The cut is half-open and coincides with both boundaries of the period."""
    first = date(2026, 3, 10)
    after = date(2026, 3, 20)
    before_cut = ValidityPeriod(
        valid_from=date(2026, 3, 1), valid_until=first, value=Decimal(2)
    )
    cut = ValidityPeriod(valid_from=first, valid_until=after, value=Decimal(3))
    after_cut = ValidityPeriod(valid_from=after, valid_until=None, value=Decimal(4))
    series = TimeSeries(periods=(before_cut, cut, after_cut))

    assert _without(series, first, after).periods == (
        before_cut,
        ValidityPeriod(
            valid_from=first, valid_until=after, gap_kind=SalaryGapKind.NOT_APPLICABLE
        ),
        after_cut,
    )


@pytest.mark.parametrize(("day", "amount"), [(10, 3), (11, 4), (20, 4), (21, 3)])
def test_later_rate_overrides_only_its_inclusive_dates(day: int, amount: int) -> None:
    """EUR 4 applies from 11 through 20 March; the open EUR 3 rate resumes after."""
    later = _night_rate(4, _COMPETENCE, date(2026, 3, 20))
    earlier = _night_rate(3, date(2026, 1, 1))

    result = with_second_level_rates(
        load_ccnl("commercio-confcommercio"), "4", (later, earlier), _COMPETENCE
    )

    assert _night_values(result, _COMPETENCE.replace(day=day)) == [Decimal(amount)]


def test_level_specific_rate_overrides_a_newer_general_rate() -> None:
    """Level 4 keeps its EUR 4 rate even when a general EUR 3 rate starts later."""
    specific = _night_rate(4, date(2026, 1, 1), levels=("4",))
    general = _night_rate(3, date(2026, 2, 1))

    result = with_second_level_rates(
        load_ccnl("commercio-confcommercio"), "4", (specific, general), _COMPETENCE
    )

    assert _night_values(result, _COMPETENCE) == [Decimal(4)]


@pytest.mark.parametrize("day", [1, 31])
def test_single_day_rate_applies_at_the_edges_of_the_month(day: int) -> None:
    """The competence day is interior, but the rate prices a whole month by day."""
    effective = _COMPETENCE.replace(day=day)
    rate = _night_rate(3, effective, effective)

    result = with_second_level_rates(
        load_ccnl("commercio-confcommercio"), "4", (rate,), _COMPETENCE
    )

    assert _night_values(result, effective) == [Decimal(3)]


@pytest.mark.parametrize(
    ("with_work_rules", "rates"),
    [
        pytest.param(True, (), id="no-rates"),
        pytest.param(
            True,
            (_night_rate(3, date(2026, 4, 1)),),
            id="outside-month",
        ),
        pytest.param(
            True,
            (_night_rate(3, date(2026, 1, 1), levels=("1",)),),
            id="other-level",
        ),
        pytest.param(
            False,
            (_night_rate(3, date(2026, 1, 1)),),
            id="no-work-rules",
        ),
    ],
)
def test_no_applicable_replacement_leaves_the_contract_unchanged(
    with_work_rules: bool, rates: tuple[SecondLevelRate, ...]
) -> None:
    """Keep the original contract when there is no rate or no work rules to amend."""
    contract = load_ccnl("commercio-confcommercio")
    if not with_work_rules:
        contract = contract.model_copy(update={"work_rules": None})

    assert with_second_level_rates(contract, "4", rates, _COMPETENCE) is contract
