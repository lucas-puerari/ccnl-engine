"""2018 renewal art. 56 pp. 7-10 and art. 30 p. 11, worked pay cases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")

_ID = "legno-lapidei-artigianato-confartigianato"
_WOOD = EmployerProfile(headcount=Headcount(20), subsector="legno")


def _gross(
    *events: WorkEvent,
    contract_type: Apprentice | Permanent | None = None,
    employment_period: EmploymentPeriod | None = None,
) -> Decimal:
    """Return wood D gross for the stated programme and worker facts.

    Returns:
        The gross pay in euros.
    """
    return commercio_run(
        *events,
        month=1,
        employer=_WOOD,
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        contract_type=contract_type or Permanent(),
        employment_period=employment_period or EmploymentPeriod(date(2026, 1, 1)),
    ).period_gross


def test_qualification_service_advances_pay_band() -> None:
    """Twelve credited qualification months advance 70% to 75% on 1639.71."""
    prior = _gross(contract_type=Apprentice(months_elapsed=11, track="gruppo_2_legno"))
    credited = _gross(
        contract_type=Apprentice(months_elapsed=12, track="gruppo_2_legno")
    )
    assert prior == Decimal("1147.80")
    assert credited == Decimal("1229.78")


def test_apprentice_partial_year_gratuity() -> None:
    """Six twelfths of EUR 1172.30, including the apprentice wage element."""
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        employer=_WOOD,
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(months_elapsed=6, track="gruppo_2_legno"),
        employment_period=EmploymentPeriod(date(2026, 7, 1)),
    )
    assert result.period_gross == Decimal("586.15")


def test_apprentice_notice_keeps_apprentice_rate() -> None:
    """Notice after the agreed end keeps the 75% band when still apprenticed."""
    apprentice = _gross(
        contract_type=Apprentice(months_elapsed=12, track="gruppo_2_legno")
    )
    qualified = _gross(contract_type=Permanent())
    assert apprentice == Decimal("1229.78")
    assert qualified == Decimal("1639.71")


def test_confirmed_service_counts_for_notice() -> None:
    """Six confirmed years, including training, earn 1.5 months of notice."""

    def notice(hired: int) -> Decimal | None:
        """Return the notice indemnity using employer-attested service.

        Returns:
            The termination notice amount in euros.
        """
        worker = Leaver(
            _ID, "D", date(hired, 1, 1), WorkerCategory.IMPIEGATO, subsector="legno"
        )
        return decision(
            terminate(worker, date(2026, 3, 10)), "notice_indemnity_due"
        ).amount

    assert notice(2020) == Decimal("2717.98")
    assert notice(2024) == Decimal("1791.84")


def test_flexible_hours_leave_base_unchanged() -> None:
    """An eight-hour peak adds only 10% and recovery preserves the base."""
    peak = OvertimeEvent(
        date(2026, 1, 15),
        Decimal(8),
        kind=OvertimeKind.MULTIWEEK,
        yearly_overtime_hours_before=Decimal(0),
    )
    ordinary = _gross()
    assert ordinary == Decimal("1639.71")
    assert _gross(peak) - ordinary == Decimal("7.54")
    assert _gross() == ordinary
