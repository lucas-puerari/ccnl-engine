"""Gomma Plastica art. 12 c. 5: a fixed amount per night shift besides the 28%.

Level E-F: 11,95 a night shift, 12,53 for the turnisti of 18 or more shifts
a week; the 28% band of the work is paid as before and the amount adds.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.inputs import ShiftKind, ShiftWorkEvent
from italian_payroll_engine.working_time.supplement.added.rules import added_supplement
from italian_payroll_engine.working_time.supplement.models import SupplementBand

_DAY = date(2026, 3, 19)


def _result(
    event: ShiftWorkEvent | HolidayWorkEvent, roles: frozenset[str] | None
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="gomma-plastica-federazione-gomma-plastica",
            level_code="E",
            opening_state=PeriodState.zero(),
            roles=roles,
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _bands(result: PeriodResult) -> dict[str, object]:
    return {
        str(d.inputs["band_code"]): d.amount
        for d in result.decisions
        if d.reason_code == "ccnl_supplement_applied"
    }


@pytest.mark.parametrize(
    ("roles", "band", "amount"),
    [
        (frozenset(), "GP_TURNO_NOTTURNO_FISSO_E_F", "23.90"),
        (
            frozenset({"turni_18_settimanali"}),
            "GP_TURNO_NOTTURNO_FISSO_E_F_18",
            "25.06",
        ),
    ],
)
def test_the_amount_adds_to_the_night_shift(
    roles: frozenset[str], band: str, amount: str
) -> None:
    """Two shifts: 2 x 11,95 or 2 x 12,53 beside the 28% of the hours."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(16), kind=ShiftKind.NIGHT, shifts=2)
    bands = _bands(_result(event, roles))
    assert bands[band] == Decimal(amount)
    assert "GP_TURNO_NOTTURNO" in bands


def test_the_amount_needs_the_shifts() -> None:
    """A night shift that does not state its shifts is rejected."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT)
    with pytest.raises(InvalidInputError, match="shifts"):
        _result(event, frozenset())


def test_no_added_band_for_other_work() -> None:
    """Holiday work takes its band alone."""
    bands = _bands(_result(HolidayWorkEvent(_DAY, hours=Decimal(8)), frozenset()))
    assert not any(code.startswith("GP_TURNO_NOTTURNO_FISSO") for code in bands)


def test_an_added_band_is_a_fixed_amount() -> None:
    """A share of the hourly base cannot be added."""
    with pytest.raises(ValueError, match="fixed amount"):
        SupplementBand.model_validate({
            "code": "X",
            "description": "x",
            "work": "night_shift",
            "rate": {
                "periods": [
                    {"valid_from": "2026-01-01", "valid_until": None, "value": "0.1"}
                ]
            },
            "hours_paid_apart": False,
            "added": True,
            "provenance": {"status": "assumed"},
        })


_GOMMA = load_ccnl("gomma-plastica-federazione-gomma-plastica")


def _terms(roles: frozenset[str] | None, *, per_hour: bool = False) -> HourlyTerms:
    ccnl = _GOMMA
    if per_hour:
        rules = ccnl.work_rules
        assert rules is not None
        supplements = rules.time_supplements
        assert supplements is not None
        bands = tuple(
            b.model_copy(update={"per_shift": False, "fixed_per_hour": True})
            if b.added
            else b
            for b in supplements.supplement_bands
        )
        ccnl = ccnl.model_copy(
            update={
                "work_rules": rules.model_copy(
                    update={
                        "time_supplements": supplements.model_copy(
                            update={"supplement_bands": bands}
                        )
                    }
                )
            }
        )
    return HourlyTerms(ccnl=ccnl, level_code="E", roles=roles)


def test_a_shift_without_kind_has_no_added_band() -> None:
    """The work of the event is not known."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), shifts=1)
    assert added_supplement(event, _terms(frozenset())) is None


def test_the_roles_must_be_stated() -> None:
    """The second column is a role: unstated roles reject the event."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT, shifts=1)
    with pytest.raises(InvalidInputError, match="roles"):
        added_supplement(event, _terms(None))


def test_an_added_band_per_hour_pays_the_hours() -> None:
    """8 hours at 11,95."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT)
    pay = added_supplement(event, _terms(frozenset(), per_hour=True))
    assert pay is not None
    assert pay.amount == Decimal("95.60")


def _by_service() -> HourlyTerms:
    rules = _GOMMA.work_rules
    assert rules is not None
    supplements = rules.time_supplements
    assert supplements is not None
    bands = tuple(
        b.model_copy(update={"service": "rota"}) if b.added else b
        for b in supplements.supplement_bands
    )
    changed = supplements.model_copy(update={"supplement_bands": bands})
    ccnl = _GOMMA.model_copy(
        update={"work_rules": rules.model_copy(update={"time_supplements": changed})}
    )
    return HourlyTerms(ccnl=ccnl, level_code="E", roles=frozenset())


def test_the_service_of_the_event_chooses_the_added_band() -> None:
    """Two shifts of the named rotation: 2 x 11,95."""
    event = ShiftWorkEvent(
        _DAY, hours=Decimal(16), kind=ShiftKind.NIGHT, shifts=2, service="rota"
    )

    pay = added_supplement(event, _by_service())

    assert pay is not None
    assert pay.amount == Decimal("23.90")


def test_the_pay_by_the_turn_records_the_rate_and_the_turns() -> None:
    """The decision shows 2 turns at 11,95."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(16), kind=ShiftKind.NIGHT, shifts=2)

    pay = added_supplement(event, _terms(frozenset()))

    assert pay is not None
    assert (pay.rate, pay.hours) == (Decimal("11.95"), Decimal(2))


def test_the_pay_by_the_hour_records_the_rate_and_the_hours() -> None:
    """The decision shows 8 hours at 11,95."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT)

    pay = added_supplement(event, _terms(frozenset(), per_hour=True))

    assert pay is not None
    assert (pay.rate, pay.hours) == (Decimal("11.95"), Decimal(8))


@pytest.mark.parametrize(
    ("roles", "shifts", "missing"),
    [
        (None, 1, "Employment.roles"),
        (frozenset(), None, "ShiftWorkEvent.shifts"),
    ],
    ids=["roles", "shifts"],
)
def test_a_missing_fact_names_the_input_and_its_alternative(
    roles: frozenset[str] | None, shifts: int | None, missing: str
) -> None:
    """The caller passes the fact or the amount itself."""
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT, shifts=shifts)

    with pytest.raises(InvalidInputError) as raised:
        added_supplement(event, _terms(roles))

    error = raised.value
    assert error.field == missing
    assert error.feature == "shift_work"
    assert error.remediation == f"Pass {missing}, or ShiftWorkEvent.supplement_amount."
    assert "ShiftWorkEvent.supplement_amount on 2026-03-19" in str(error)


def test_an_amount_by_the_hour_needs_the_hours() -> None:
    """Without the hours the event is rejected, not paid nothing."""
    event = ShiftWorkEvent(_DAY, kind=ShiftKind.NIGHT, shifts=1)
    with pytest.raises(InvalidInputError, match=r"ShiftWorkEvent\.hours"):
        added_supplement(event, _terms(frozenset(), per_hour=True))
