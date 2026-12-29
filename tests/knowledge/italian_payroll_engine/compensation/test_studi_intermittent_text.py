"""The intermittent worker of the Studi professionali, art. 58.

CCNL Studi professionali, testo ufficiale April 2026, PDF sha256 35cc1ec44a28,
pp. 80-81: "La retribuzione [...] è su base oraria e si ottiene dividendo per
170 la retribuzione base", to which "possono essere aggiunti e pagati
direttamente nel mese [...], in proporzione, i ratei delle mensilità
aggiuntive, le ferie e i permessi retribuiti".

By hand, level 3 with two scatti, 1,750.37 a month: an hour 10.2963, eighty
823.70. On them 2/12 for the 13th and 14th 137.28, 1/12 for the ferie 68.64,
and for the permits 72 hours (40 of art. 91, 32 of the abolished festivities)
over 2,040: 29.07. The lines are rounded apart, a cent more.

At the end, art. 147 (PDF p. 130): the indemnity of the notice is "comprensiva dei
ratei di tredicesima mensilità e quattordicesima mensilità", whoever the worker is:
a month of notice at level 3, 1,706.37 x 14 / 12 = 1,990.77.  The text gives no
measure for the hours of an intermittent worker: the month is the whole one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PayrollRun, PeriodFacts
from italian_payroll_engine.errors import MissingRequiredFactError, OutOfScopeError
from italian_payroll_engine.events import (
    IntermittentAvailabilityEvent,
    NoticeIndemnityEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import decision

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_ROLE = frozenset({"lavoro_intermittente"})


def _run(
    hours: str | None,
    *events: WorkEvent,
    roles: frozenset[str] = _ROLE,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    worked = None if hours is None else ContributableHours(Decimal(hours))
    return commercio_run(
        *events,
        facts=PeriodFacts(ordinary_hours_worked=worked),
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
        roles=roles,
        **worker,
    )


def _pay(result: PeriodResult) -> dict[str, str]:
    """Return the earnings of the run by the start of their identifiers.

    Returns:
        The items but the contributions, the taxes and the TFR.
    """
    return {
        i.item_id.split("_2026")[0]: str(i.amount)
        for i in result.pay_items
        if not i.item_id.startswith(("inps", "irpef", "tfr", "evt"))
    }


def test_the_hours_and_the_shares_paid_with_them() -> None:
    """Eighty hours, with the ratei, the ferie and the permits: 1,058.71."""
    result = _run("80")

    assert _pay(result) == {
        "base_salary": "803.00",
        "seniority": "20.71",
        "ratei_mensilita": "137.29",
        "ferie": "68.64",
        "permessi": "29.07",
    }
    assert result.period_gross == Decimal("1058.71")
    assert not result.extra_months
    assert not result.leave_balances
    tfr = next(i for i in result.pay_items if i.item_id.startswith("tfr"))
    assert tfr.amount == Decimal("73.12")


@pytest.mark.parametrize(
    ("worker", "permits"),
    [
        ({"employment_period": EmploymentPeriod(date(2025, 6, 1))}, "12.60"),
        ({"employment_period": EmploymentPeriod(date(2024, 6, 1))}, "20.47"),
        ({"employment_period": EmploymentPeriod(date(2024, 3, 1))}, "24.40"),
        ({"full_time_week_days": 6}, "39.57"),
    ],
    ids=["no-rol-in-ten-months", "half-in-22-months", "three-quarters", "six-days"],
)
def test_the_permits_go_by_the_seniority(worker: dict[str, Any], permits: str) -> None:
    """32 hours and the share of the 40, or of the 66 of a six-day week."""
    assert _pay(_run("80", **worker))["permessi"] == permits


def test_the_permits_need_the_day_of_the_hire() -> None:
    """Without it the share of art. 91 c. 3 is not known."""
    with pytest.raises(MissingRequiredFactError, match="employment_period"):
        _run("80", employment_period=None)


def test_a_call_revoked_too_late_is_paid_as_a_day() -> None:
    """Art. 58 c): the caller states eight hours more, 82.37 and their shares."""
    more = _run("88").period_gross - _run("80").period_gross
    assert more == Decimal("105.87")


def test_the_hours_are_the_fact_the_pay_needs() -> None:
    """Without the hours nothing is paid and the run says why."""
    result = _run(None)
    assert not result.period_gross
    assert "hourly_pay_hours_unknown" in {i.code for i in result.issues}


def test_the_availability_keeps_its_base() -> None:
    """A month waiting, no hour worked: 30% of 1,750.37 x 14 / 12 = 612.63."""
    waiting = IntermittentAvailabilityEvent(date(2026, 3, 31), Decimal(1))
    assert _run("0", waiting).period_gross == Decimal("612.63")


def test_the_thirteenth_is_already_paid() -> None:
    """The ratei went with the hours: no run of December for them."""
    with pytest.raises(OutOfScopeError, match="thirteenth in a percentage"):
        commercio_run(
            run=PayrollRun.thirteenth(2026, 12),
            month=12,
            ccnl_id="studi-professionali-confprofessioni",
            level_code="3",
            roles=_ROLE,
        )


@pytest.mark.parametrize("roles", [_ROLE, frozenset()], ids=["hours", "month"])
def test_the_notice_holds_the_ratei(roles: frozenset[str]) -> None:
    """The same month and its twelfths, paid by the hour or by the month."""
    period = EmploymentPeriod(
        date(2024, 1, 1),
        date(2026, 3, 31),
        TerminationCause.DISMISSAL,
        just_cause=False,
    )
    result = _run(
        "80",
        NoticeIndemnityEvent(date(2026, 3, 31)),
        roles=roles,
        employment_period=period,
    )

    assert decision(result, "notice_indemnity_due").amount == Decimal("1990.77")
    if roles:
        (end,) = (
            d for d in result.decisions if d.reason_code == "leave_paid_with_hours"
        )
        assert end.amount == Decimal(0)
        assert end.status.value == "final"


def test_another_worker_keeps_the_month() -> None:
    """Without the role the hours change nothing: 1,750.37."""
    result = _run("80", roles=frozenset())
    assert _pay(result) == {"base_salary": "1706.37", "seniority": "44.00"}
    assert result.leave_balances
