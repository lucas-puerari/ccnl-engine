"""Hand oracle: the EDR 2024 of the Autoferrotranvieri on the other institutes.

Intesa 11 dicembre 2024, p. 2: "Tale EDR viene erogato per 14 mensilità, non
rientra nella retribuzione normale, è comprensivo dell'incidenza su tutti gli
istituti diretti, indiretti e differiti di legge e di contratto e non è utile
ai fini del trattamento di fine rapporto e della contribuzione del Fondo
Priamo."  Parametro 100: tabellare 1,288.97 (March 2026) and 1,346.11 (from
August 2026), EDR 22.86 (40 x 100 / 175).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode

_SLUG = "autoferrotranvieri-internavigatori"


def _run(year: int, month: int, *events: object) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(80)),
            period_id=PeriodId(year=year, month=month),
            payment_date=date(year, month, 27),
            ccnl_id=_SLUG,
            level_code="100",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=events,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {item.item_id: item.amount for item in result.pay_items}


@pytest.mark.census("autoferrotranvieri-internavigatori")
def test_the_edr_is_paid_whole_in_a_month_of_sickness() -> None:
    """Five sick days, 9 to 13 March 2026: the quota is the tabellare's.

    Absence 1,288.97 x 5 / 26 = 247.88 and carenza 1,288.97 x 3 / 26 =
    148.73; with the EDR they were 252.28 and 151.37.  The EDR is neither
    deducted nor topped up.
    """
    episode = sickness_episode("s", date(2026, 3, 9), date(2026, 3, 13))
    items = _items(_run(2026, 3, episode))

    assert items["allowance_EDR_2024_2026-03-regular"] == Decimal("22.86")
    assert items["2026-03-regular_evt0_abs"] == money(
        Decimal("1288.97") * 5 / Decimal(26)
    )
    assert items["2026-03-regular_evt0_crnz"] == money(
        Decimal("1288.97") * 3 / Decimal(26)
    )


def test_a_holiday_on_sunday_pays_the_quota_without_the_edr() -> None:
    """25 April 2027 is a Sunday: 1,346.11 / 30 = 44.87, not 45.63."""
    items = _items(_run(2027, 4))

    assert items["sunday_holiday_2027-04-regular"] == money(
        Decimal("1346.11") / Decimal(30)
    )
