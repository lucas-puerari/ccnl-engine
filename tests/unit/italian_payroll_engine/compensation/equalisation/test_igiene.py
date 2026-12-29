"""The ERAP and the C.R.A. of Igiene ambientale, by level, month and employer.

Ipotesi 9/12/2025, p. 3 (sha256
1b78a829bbce209caa6bddfe0831eccc4111b4899a8704e123db1c4a266ca9df): 216
euro on the parametro medio 130,07 for 2026 and 2027; the firms without a
premio di risultato apply the accordo 10 febbraio 2023 (testo consolidato,
Allegato 3, PDF pp. 221-226, sha256
57764d9dc31e831e38fca306b9d29c0978d21fefc5dab8e09593d75ab055f756): paid in
March of the year after, by the months of the year with at least 15 days,
"parametrato sul livello di appartenenza", in addition to the C.R.A. of
art. 2 lett. C c. 12 (150 euro a head, March, PDF p. 14).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.rules import equalisation_outcome
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("igiene-ambientale-utilitalia")
_CRA = Decimal("150.00")


def _request(
    level: str = "C2s",
    *,
    year: int = 2027,
    month: int = 3,
    hired: date = date(2020, 1, 1),
    ended: date | None = None,
    premium: bool | None = False,
    company: tuple[SecondLevelElement, ...] = (),
    individual: tuple[IndividualElement, ...] = (),
    part_time: bool = False,
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            prior_year=PriorYearTaxFacts(),
            period_id=PeriodId(year=year, month=month),
            level_code=level,
            employment_period=EmploymentPeriod(hired, ended),
            individual_elements=individual,
            weekly_hours=WeeklyHours(Decimal(19)) if part_time else None,
            full_time_weekly_hours=WeeklyHours(Decimal(38)) if part_time else None,
            employer=SimpleNamespace(
                second_level_premium=premium,
                second_level_elements=company,
                options={},
            ),
        ),
    )


def _paid(
    request: PeriodCalculationRequest, kind: RunKind = RunKind.REGULAR
) -> list[Decimal]:
    return [e.amount for e in equalisation_outcome(request, _CCNL, kind).events]


@pytest.mark.parametrize(
    ("level", "erap"),
    [
        ("Q", "365.34"),
        ("A1", "332.13"),
        ("C2s", "216.00"),
        ("C2", "210.90"),
        ("D2", "149.46"),
    ],
)
def test_the_erap_2026_by_level_in_march_2027(level: str, erap: str) -> None:
    """216 x parametro (from 1 October 2026) / 130,07, with the C.R.A. of 150."""
    assert _paid(_request(level)) == [_CRA, Decimal(erap)]


def test_the_erap_2027_is_paid_in_march_2028() -> None:
    """The ERAP of 2027, the same table, the year after."""
    assert _paid(_request("Q", year=2028)) == [_CRA, Decimal("365.34")]


@pytest.mark.parametrize(("year", "month"), [(2027, 2), (2027, 4), (2026, 3)])
def test_no_erap_outside_march_after_its_year(year: int, month: int) -> None:
    """March only; in March 2026 the C.R.A. alone (no ERAP of 2025)."""
    expected = [_CRA] if (year, month) == (2026, 3) else []
    assert _paid(_request(year=year, month=month)) == expected


def test_a_firm_with_a_company_premio_di_risultato_pays_neither() -> None:
    """The ERAP and the C.R.A. are owed only where no PdR is bargained."""
    assert _paid(_request(premium=True)) == []


def test_a_company_agreement_in_force_closes_both() -> None:
    """A PdR of 2026 and 2027 closes the ERAP of 2026 and the C.R.A. of 2027."""
    company = SecondLevelElement(
        "premio",
        Decimal(10),
        SecondLevelAgreement.COMPANY,
        valid_from=date(2026, 1, 1),
    )
    assert _paid(_request(company=(company,))) == []


def test_an_unstated_premium_leaves_both_out() -> None:
    """Without the employer fact the run names the elements it leaves out."""
    outcome = equalisation_outcome(_request(premium=None), _CCNL, RunKind.REGULAR)
    assert outcome.events == ()
    assert outcome.unknown_codes == ("CRA", "ERAP_2026")


def test_a_half_part_time_is_paid_half() -> None:
    """Both in proportion to the hours: 19 of 38."""
    assert _paid(_request(part_time=True)) == [Decimal("75.00"), Decimal("108.00")]


def test_a_fraction_of_15_days_counts_as_a_month() -> None:
    """Hired 17 November 2026: 14 days of November, so December alone counts."""
    assert _paid(_request(hired=date(2026, 11, 16))) == [
        Decimal("25.00"),
        Decimal("36.00"),
    ]
    assert _paid(_request(hired=date(2026, 11, 17))) == [
        Decimal("12.50"),
        Decimal("18.00"),
    ]


def test_an_ad_personam_does_not_reduce_them() -> None:
    """The ad personam of Q stays on top: 'in aggiunta al CRA/EGR'."""
    element = IndividualElement(
        "ad_personam", Decimal("153.34"), absorbable=False, as_of=date(2026, 2, 1)
    )
    assert _paid(_request("Q", individual=(element,))) == [
        _CRA,
        Decimal("365.34"),
    ]


def test_a_termination_in_february_settles_the_year_before() -> None:
    """Left on 10 February 2027: the 2026 amounts with the final settlement."""
    request = _request(month=2, ended=date(2027, 2, 10))
    assert _paid(request, RunKind.TERMINATION) == [
        _CRA,
        Decimal("216.00"),
        Decimal("12.50"),
        Decimal("18.00"),
    ]


def test_a_termination_in_the_year_pays_its_ratei() -> None:
    """Left on 20 June 2026: six months of 2026 of the C.R.A. and the ERAP."""
    request = _request(year=2026, month=6, ended=date(2026, 6, 20))
    assert _paid(request, RunKind.TERMINATION) == [
        Decimal("75.00"),
        Decimal("108.00"),
    ]
