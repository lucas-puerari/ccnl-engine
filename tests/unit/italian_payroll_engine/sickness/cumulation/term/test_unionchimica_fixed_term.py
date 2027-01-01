"""Hand oracles: Unionchimica art. 3, a quarter of the contract, six months at most.

In working days from the hire date, Mondays to Fridays without the holidays.

- Three months from 1 August 2026: 21 + 22 + 22 = 65, a quarter 16.25, 17 days.
- 2026 has 261 weekdays, seven of them holidays (1 and 6 January, 6 April, 1 May,
  2 June, 8 and 25 December): twelve months are 254 days, a quarter 63.5, 64.
- Past 24 months a quarter is more than six months: 36 months count as 24.  2027
  has 261 weekdays too, seven of them holidays (1 and 6 January, 29 March, 2
  June, 4 October, 1 November, 8 December): 508 days, a quarter is 127.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.cumulation.term import rules
from italian_payroll_engine.sickness.cumulation.term.rules import capped
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )

_WORKER = SicknessWorker(fixed_term=True, holidays=load_national_holidays())


def _cumulation(ccnl_id: str) -> SicknessCumulation:
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.cumulation is not None
    return rules.sickness_rules.cumulation


_OWN = _cumulation("chimica-affini-pmi-unionchimica")


@pytest.mark.parametrize(
    ("hired", "months", "days"),
    [
        (date(2026, 8, 1), 3, 17),
        (date(2026, 1, 1), 12, 64),
        (date(2026, 1, 1), 24, 127),
        (date(2026, 1, 1), 36, 127),
    ],
)
def test_a_quarter_of_the_working_days(hired: date, months: int, days: int) -> None:
    """At most the limit of the band."""
    worker = replace(_WORKER, hired_on=hired, contract_months=months)

    assert capped(_OWN, worker, 215) == days
    assert capped(_OWN, worker, 10) == 10
    assert capped(_OWN, replace(worker, fixed_term=False), 215) == 215


def test_without_the_hire_date_the_months_are_of_thirty_days() -> None:
    """A quarter of 90 days, 23; of 36 months, 180 days."""
    assert capped(_OWN, replace(_WORKER, contract_months=3), 215) == 23
    assert capped(_OWN, replace(_WORKER, contract_months=36), 215) == 180


def test_the_counts_in_calendar_days_keep_the_months() -> None:
    """Unimatica has the same quarter: twelve months are 90 days."""
    worker = replace(_WORKER, hired_on=date(2026, 1, 1), contract_months=12)

    assert capped(_cumulation("informatica-pmi-unimatica"), worker, 400) == 90


def test_a_term_band_needs_the_planned_length() -> None:
    """The error reports its feature and how to supply the missing length."""
    cumulation = _cumulation("chimica-farmaceutica-federchimica")
    with pytest.raises(MissingRequiredFactError) as raised:
        rules.band_of(cumulation, _WORKER, 12)
    assert (raised.value.code, raised.value.feature, raised.value.remediation) == (
        "missing_required_fact",
        "sickness",
        "State the planned length of the contract in months.",
    )


def test_a_calendar_band_without_a_window_uses_only_this_illness() -> None:
    """A 1 February start gets February's 28 days, despite a January episode."""
    start = date(2026, 2, 1)
    prior = SicknessEpisode("prior", date(2026, 1, 21), date(2026, 1, 22))
    treatment = cast(
        "CumulativeTreatment",
        SimpleNamespace(
            episode=SicknessEpisode("sample", start, start),
            earlier=(prior,),
            cumulation=_OWN,
        ),
    )
    band = _OWN.band_of(12).model_copy(
        update={"window_months": None, "full_pay_months": 1}
    )
    assert rules.calendar_band(treatment, band).full_pay_days == 28


@pytest.mark.parametrize("certified", [True, False])
def test_therapy_days_are_paid_in_full_only_on_the_stated_day(certified: bool) -> None:
    """A certified day receives the whole rate instead of half pay."""
    day = date(2026, 3, 10)
    cumulation = _cumulation("sanita-privata-aiop-aris")
    episode = SicknessEpisode(
        "sample", day, day, excluded_comporto_days=(day,) if certified else ()
    )
    treatment = cast(
        "CumulativeTreatment", SimpleNamespace(cumulation=cumulation, episode=episode)
    )
    half = Decimal(".5")
    actual = rules.therapy_day(treatment, day, CcnlDay(False, half, half))
    expected = Decimal(1) if certified else half
    assert (actual.rate, actual.carenza_rate, actual.beyond_comporto) == (
        expected,
        expected,
        False,
    )


def test_therapy_cap_floors_a_fractional_day() -> None:
    """At half of a 15-day limit the 10 therapy days are capped at seven."""
    cumulation = _OWN.model_copy(update={"therapy_cap_share": Decimal(".5")})
    assert rules.therapy_left_out(cumulation, 10, 15) == 7
