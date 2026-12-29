"""The share of a job two workers hold, under a minimum paid whatever the hours."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import SharedWeeklyHours, WeeklyHours
from italian_payroll_engine.working_time.flat_pay.rules import job_shared

_REDUCED = load_ccnl("lavoro-domestico-convivente-orario-ridotto")
_CHAIN = MonthlyPayChain(base=Decimal(900), seniority=Decimal(90), allowances=())


def test_a_shared_job_gives_each_worker_the_share_of_the_hours() -> None:
    """10 of 30 hours: a third of the pay, up to the 30 hours of art. 14."""
    shared = SharedWeeklyHours(Decimal(10), job_hours=Decimal(30))
    chain = job_shared(_CHAIN, _REDUCED, shared)

    assert (chain.base, chain.seniority) == (Decimal(300), Decimal(30))


@pytest.mark.parametrize("hours", [None, WeeklyHours(Decimal(10))])
def test_the_job_of_one_worker_is_paid_whole(hours: WeeklyHours | None) -> None:
    """Art. 14 c. 2: "interamente corrisposta [...] qualunque sia l'orario"."""
    assert job_shared(_CHAIN, _REDUCED, hours) is _CHAIN


def test_another_regime_already_pays_by_the_hours() -> None:
    """The full table is not flat, so its chain is not scaled twice."""
    shared = SharedWeeklyHours(Decimal(10), job_hours=Decimal(40))

    ccnl = load_ccnl("lavoro-domestico-convivente")
    assert job_shared(_CHAIN, ccnl, shared) is _CHAIN


def test_a_job_over_the_ceiling_is_refused() -> None:
    """31 hours are outside art. 14 c. 2."""
    shared = SharedWeeklyHours(Decimal(10), job_hours=Decimal(31))
    with pytest.raises(InvalidInputError) as error:
        job_shared(_CHAIN, _REDUCED, shared)

    assert str(error.value).startswith(
        "CCNL lavoro-domestico-convivente-orario-ridotto pays its minimum up to 30"
    )
    assert error.value.field == "SharedWeeklyHours.job_hours"
    assert error.value.feature == "employment_facts"
