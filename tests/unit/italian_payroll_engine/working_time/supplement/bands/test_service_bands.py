"""Hand oracle: the night service of the Farmacie private, by its kind.

CCNL Farmacie private art. 19 (PDF p. 13): the night service with the doors
open pays 20% of the normal pay for the first 8 hours, with the doors closed
16%; beyond 8 hours the hourly pay of fact is due on top, with 20% or 10%.
Level 1, June 2026: 1,429.19 + 25.30 + 530.45 + 10.33 = 1,995.27 a month
over 173 = 11.5333 an hour.  8 hours: 18.45 doors open, 14.76 closed;
beyond 8 with the doors closed 9.23, the hours themselves 92.27.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.hourly.validators import Unstated
from italian_payroll_engine.working_time.inputs import NightShiftEvent
from italian_payroll_engine.working_time.supplement.bands.rules import (
    _in_force,
    band_for,
)
from italian_payroll_engine.working_time.supplement.models import (
    SupplementBand,
    SupplementWork,
)

pytestmark = pytest.mark.census("farmacie-private-h121")


def test_the_service_must_be_a_code() -> None:
    """A blank service is rejected."""
    with pytest.raises(InvalidInputError, match=r"NightShiftEvent\.service"):
        NightShiftEvent(date(2026, 6, 10), hours=Decimal(8), service=" ")


def _by_service(work: SupplementWork) -> HourlyTerms:
    band = SupplementBand.model_validate({
        "code": "X",
        "description": "by the service",
        "work": work.value,
        "rate": {
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "value": "0.1"}
            ]
        },
        "service": "rota",
        "hours_paid_apart": False,
        "provenance": {"status": "missing"},
    })
    ccnl = load_ccnl("farmacie-private-h121")
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    supplements = rules.time_supplements.model_copy(
        update={"supplement_bands": (band,)}
    )
    changed = rules.model_copy(update={"time_supplements": supplements})
    return HourlyTerms(
        ccnl=ccnl.model_copy(update={"work_rules": changed}), roles=frozenset()
    )


@pytest.mark.parametrize(
    ("work", "event"),
    [
        (SupplementWork.DAY_SHIFT, "ShiftWorkEvent"),
        (SupplementWork.NIGHT_SHIFT, "ShiftWorkEvent"),
        (SupplementWork.NIGHT, "NightShiftEvent"),
        (SupplementWork.NIGHT_EARLY, "NightShiftEvent"),
        (SupplementWork.HOLIDAY, "HolidayWorkEvent"),
    ],
)
def test_the_missing_service_is_asked_of_the_event_of_the_work(
    work: SupplementWork, event: str
) -> None:
    """The fact to state is the service of that kind of event."""
    found = band_for(_by_service(work), work, date(2026, 6, 10))

    assert isinstance(found, Unstated)
    assert found.field == f"{event}.service"


@pytest.mark.parametrize(
    ("day", "codes"), [(5, []), (6, ["ABI_TOURIST_SATURDAY"]), (7, [])]
)
def test_a_band_of_some_weekdays_is_in_force_on_those(
    day: int, codes: list[str]
) -> None:
    """The Saturday allowance of bank consultants: 6 June 2026 is a Saturday."""
    ccnl = load_ccnl("bancari-abi")
    terms = HourlyTerms(ccnl=ccnl, roles=frozenset(), level_code="3A1")
    found = _in_force(terms, SupplementWork.DAY_SHIFT, date(2026, 6, day), added=False)
    saturday = [band.code for band, _ in found if band.code == "ABI_TOURIST_SATURDAY"]
    assert saturday == codes
