"""Cooperative sociali art. 71 and 28: sickness in the prova, the educatore track.

D2 operaio, March 2026, 1,727.83 a month by 26: 66.455 a day.  Episode of
Monday 2 to Friday 13 March: 11 payable days, 731.01.  Past the prova:
carenza 2-4 March 3 days 199.37, then 8 days 531.64 with INPS at 50%,
265.82, and the integration to 100%, 265.82.  Prova to 5 March: no
carenza; INPS 50% of day 5 (33.23) and of the 7 days from 6 March
(465.19 / 2 = 232.60), 265.83; the integration of the 7 days only, 232.59.

Art. 28 N.2: the titled educatore professionale is an apprentice of D2 for
24 months, 90% from the thirteenth month: 1,727.83 * 0.90 = 1,555.05.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req, _sick


def _request(*events: object) -> PeriodCalculationRequest:
    return _req(
        3,
        *events,
        slug="cooperative-sociali",
        level="D2",
        category=WorkerCategory.OPERAIO,
    )


_EPISODE = sickness_episode("c", date(2026, 3, 2), date(2026, 3, 13))


@pytest.mark.census("cooperative-sociali")
@pytest.mark.parametrize(
    ("period", "expected"),
    [
        (
            EmploymentPeriod(
                started_on=date(2025, 9, 1), probation_until=date(2025, 10, 15)
            ),
            {"abs": "731.01", "crnz": "199.37", "inps": "265.82", "intg": "265.82"},
        ),
        (
            EmploymentPeriod(
                started_on=date(2026, 2, 1), probation_until=date(2026, 3, 5)
            ),
            {"abs": "731.01", "inps": "265.83", "intg": "232.59"},
        ),
    ],
)
def test_the_prova_has_the_inps_share_alone(
    period: EmploymentPeriod, expected: dict[str, str]
) -> None:
    """Days of the prova take no carenza and no integration."""
    request = replace(_request(_EPISODE), employment_period=period)
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    assert _sick(result) == {k: Decimal(v) for k, v in expected.items()}


@pytest.mark.census("cooperative-sociali")
def test_the_titled_educatore_track_pays_ninety_percent_from_month_13() -> None:
    """Month 13 of the 24-month track: 1,555.05."""
    request = replace(
        _request(),
        contract_type=Apprentice(
            months_elapsed=12, track="professionalizzante_educatore_titolato_24m"
        ),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (base,) = (i.amount for i in result.pay_items if i.item_id.startswith("base_"))
    assert base == Decimal("1555.05")


def test_a_d2_apprentice_states_the_track() -> None:
    """D2 has two tracks: the run asks which."""
    request = replace(_request(), contract_type=Apprentice(months_elapsed=12))
    with pytest.raises(OutOfScopeError, match=r"set Apprentice\.track"):
        calculate_period(
            request, repo=bundled_repository(), resolver=bundled_policies()
        )
