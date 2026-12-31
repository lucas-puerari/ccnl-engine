"""Hand oracle: the Chimica apprentice, one category below, at the minimo.

Stesura of 22/9/2012 art. 3 A (CNEL n. 468, p. 22): "il contratto è
suddiviso in due periodi di uguale durata": first "Una categoria inferiore
a quella di destinazione", then "Categoria di destinazione", both at the
"Minimo contrattuale senza I.P.O.".  From 1 December 2025 the minimo of
category E is 1815.87 and of category D 2008.03 (renewal of 2025, p. 48).
The first half pays the highest position of the category below (E1 for a
D destination); the month of the midpoint of an odd programme is paid as
the second half (worker-favourable reading).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.apprenticeship.ladder.rules import track_level
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.apprenticeship.rules import (
    _apprentice_chain,
    apprentice_pay_level,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_ID = "chimica-farmaceutica-federchimica"
_EVERY = load_ccnl(_ID)
#: The agreement of the chemical sector, without the tracks of the other two.
_CCNL = _EVERY.model_copy(
    update={
        "apprenticeship": tuple(t for t in _EVERY.apprenticeship if not t.subsectors)
    }
)


def _track() -> ApprenticeshipUnderClassification:
    (track,) = _CCNL.apprenticeship
    assert isinstance(track, ApprenticeshipUnderClassification)
    return track


_TRACK = _track()
_HIRED = date(2026, 1, 1)


@pytest.mark.parametrize(
    ("destination", "first"),
    [
        ("E4", "F"),
        ("E1", "F"),
        ("D3", "E1"),
        ("D1", "E1"),
        ("C2", "D1"),
        ("C1", "D1"),
        ("B2", "C1"),
        ("A3", "B1"),
        ("A1", "B1"),
    ],
)
def test_the_first_half_is_the_top_of_the_category_below(
    destination: str, first: str
) -> None:
    """Programme of 12 months: months 0-5 one category below, 6-11 at it."""
    paid = [
        apprentice_pay_level(
            _CCNL, destination, Apprentice(months_elapsed=m, programme_months=12)
        )
        for m in (0, 5, 6, 11)
    ]
    assert paid == [first, first, destination, destination]


@pytest.mark.parametrize(
    ("months", "paid"), [(2, "E1"), (3, "D2"), (4, "D2")], ids=["2", "3", "4"]
)
def test_the_midpoint_month_of_an_odd_programme_is_the_second_half(
    months: int, paid: str
) -> None:
    """Seven months: the midpoint falls in month 3, paid at the destination."""
    apprentice = Apprentice(months_elapsed=months, programme_months=7)
    assert apprentice_pay_level(_CCNL, "D2", apprentice) == paid


def test_no_category_below_the_lowest() -> None:
    """Level F has no track; a group so far below does not exist."""
    with pytest.raises(OutOfScopeError):
        apprentice_pay_level(_CCNL, "F", Apprentice(months_elapsed=0))
    e4 = _CCNL.level_by_code("E4")
    with pytest.raises(OutOfScopeError, match="no group 2 below"):
        track_level(_CCNL, _TRACK, e4, 2, None)
    assert track_level(_CCNL, _TRACK, e4, 0, None) is e4


def _gross(months: int, *, premium: bool) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="D2",
                contract_type=Apprentice(months_elapsed=months, programme_months=12),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=premium
            ),
        )
    )
    return result.period_gross


@pytest.mark.parametrize(
    ("months", "premium", "gross"),
    [
        (2, True, "1815.87"),  # the minimo of E, no IPO of E1
        (8, True, "2008.03"),  # the minimo of D, no IPO of D2
        (2, False, "1841.87"),  # 1815.87 + the elemento perequativo of E, 26
        (8, False, "2039.03"),  # 2008.03 + the elemento perequativo of D, 31
    ],
)
def test_march_2026_pays_the_minimo_of_the_category(
    months: int, premium: bool, gross: str
) -> None:
    """A D2 apprentice of 12 months in March 2026, by half."""
    assert _gross(months, premium=premium) == Decimal(gross)


def test_an_element_the_apprentice_is_not_owed_is_not_read() -> None:
    """An EDR of D1 without an amount yet does not stop the second half."""
    gap = TimeSeries.model_validate({
        "periods": [
            {"valid_from": "2024-07-01", "valid_until": None, "gap_kind": "unknown"}
        ]
    })
    d1 = _CCNL.level_by_code("D1")
    unread = d1.model_copy(
        update={
            "fixed_allowances": tuple(
                a.model_copy(update={"monthly": gap}) if a.code == "EDR" else a
                for a in d1.fixed_allowances
            )
        }
    )
    levels = tuple(unread if lv.code == "D1" else lv for lv in _CCNL.levels)
    ccnl = _CCNL.model_copy(update={"levels": levels})
    second = Apprentice(months_elapsed=8, programme_months=12)

    chain, *_ = _apprentice_chain(
        ccnl, unread, second, 0, frozenset(), date(2026, 3, 1)
    )

    assert chain.base == Decimal("2008.03")
    assert "EDR" not in {a.code for a, _ in chain.allowances}


def _series(value: str) -> dict[str, object]:
    return {
        "periods": [{"valid_from": "2024-07-01", "valid_until": None, "value": value}]
    }


@pytest.mark.parametrize(
    ("groups", "minimum", "match"),
    [
        ({"D2": "D", "E1": "E"}, {"D": _series("1")}, "only them"),
        ({}, {"D": _series("1")}, "only them"),
        ({"E1": "E"}, {"E": _series("1")}, "lacks the destination"),
    ],
)
def test_the_groups_must_match_their_minima(
    groups: dict[str, str], minimum: dict[str, object], match: str
) -> None:
    """Every group has its minimo, and every destination its group."""
    track = {
        "name": "x",
        "destination_levels": ["D2"],
        "periods": [
            {"months_from": 0, "months_until": None, "levels_below": 1, "half": 1},
            {"months_from": 0, "months_until": None, "levels_below": 0, "half": 2},
        ],
        "level_groups": groups,
        "minimum_by_group": minimum,
    }
    with pytest.raises(ValidationError, match=match):
        ApprenticeshipUnderClassification.model_validate(track)
