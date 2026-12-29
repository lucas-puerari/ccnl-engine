"""Commercio and Confesercenti art. 149, DMO art. 129: the managers' overtime.

"Al personale preposto alla direzione tecnica o amministrativa dell'azienda o di
un reparto di essa [...] e cioè i gerenti, i direttori tecnici o
amministrativi, i capi ufficio ed i capi reparto [...] non è dovuto alcun
compenso speciale salvo per i servizi di notte o nei giorni festivi": the 30%
alone on the Sunday hours, the hour and 30% on a holiday, the hour and 50% at
night.  The classification has the capo ufficio and the gerente at the first
level, the capo reparto at the second.

March 2026, four hours: first level 2,504.06 / 168 = 14.9051 an hour, second
2,233.58 / 168 = 13.2951, third 1,981.84 / 168 = 11.7967.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = [
    pytest.mark.census("commercio-confcommercio"),
    pytest.mark.census("dmo-federdistribuzione"),
    pytest.mark.census("terziario-confesercenti"),
]

_K = OvertimeKind
_THURSDAY, _SUNDAY = date(2026, 3, 12), date(2026, 3, 8)
_MANAGER, _NONE = frozenset({"preposto_direzione"}), frozenset[str]()
_NOTICE = "overtime_role_exclusion_unknown"
_COMMERCIO, _CONFESERCENTI, _DMO = (
    "commercio-confcommercio",
    "terziario-confesercenti",
    "dmo-federdistribuzione",
)


def _run(
    ccnl: str,
    level: str,
    roles: frozenset[str] | None,
    kind: OvertimeKind,
    *,
    before: int | None = None,
    subsector: str | None = None,
) -> PeriodResult:
    day = _SUNDAY if kind is _K.SUNDAY else _THURSDAY
    hours = None if before is None else Decimal(before)
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl,
            level_code=level,
            roles=roles,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(
                OvertimeEvent(day, Decimal(4), kind=kind, weekly_hours_before=hours),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.parametrize(
    ("ccnl", "level", "sunday", "holiday", "night"),
    [
        (_COMMERCIO, "1", "17.89", "77.51", "89.43"),
        (_COMMERCIO, "2", "15.95", "69.13", "79.77"),
        (_CONFESERCENTI, "I", "17.89", "77.51", "89.43"),
        (_CONFESERCENTI, "II", "15.95", "69.13", "79.77"),
        (_DMO, "I", "17.89", "77.51", "89.43"),
        (_DMO, "II", "15.95", "69.13", "79.77"),
    ],
    ids=[
        "commercio-1",
        "commercio-2",
        "confesercenti-I",
        "confesercenti-II",
        "dmo-I",
        "dmo-II",
    ],
)
def test_the_overtime_of_a_manager(
    ccnl: str, level: str, sunday: str, holiday: str, night: str
) -> None:
    """Nothing on a weekday, before and past the 48th hour, or on a Saturday."""
    for kind, before in ((_K.WEEKDAY, 40), (_K.WEEKDAY, 48), (_K.SATURDAY, 40)):
        result = _run(ccnl, level, _MANAGER, kind, before=before)
        assert _paid(result) == [Decimal(0)], (kind, before)
    paid = [
        _paid(_run(ccnl, level, _MANAGER, kind))
        for kind in (_K.SUNDAY, _K.HOLIDAY, _K.NIGHT)
    ]
    assert paid == [[Decimal(sunday)], [Decimal(holiday)], [Decimal(night)]]


@pytest.mark.parametrize(
    ("ccnl", "level"),
    [(_COMMERCIO, "2"), (_CONFESERCENTI, "II"), (_DMO, "II")],
    ids=["commercio", "confesercenti", "dmo"],
)
@pytest.mark.parametrize(
    ("kind", "before", "pay"),
    [
        (_K.WEEKDAY, 40, "61.16"),
        (_K.WEEKDAY, 48, "63.82"),
        (_K.SATURDAY, 40, "61.16"),
        (_K.SUNDAY, None, "69.13"),
    ],
    ids=["weekday", "past-48", "saturday", "sunday"],
)
def test_the_duties_not_stated(
    ccnl: str, level: str, kind: OvertimeKind, before: int | None, pay: str
) -> None:
    """Paid as to any worker of the level: only the missing roles give a notice."""
    unknown = _run(ccnl, level, None, kind, before=before)
    stated = _run(ccnl, level, _NONE, kind, before=before)

    assert _paid(unknown) == _paid(stated) == [Decimal(pay)]
    assert _NOTICE in {i.code for i in unknown.issues}
    assert _NOTICE not in {i.code for i in stated.issues}


@pytest.mark.parametrize(
    ("ccnl", "level"),
    [(_COMMERCIO, "3"), (_CONFESERCENTI, "III"), (_DMO, "III")],
    ids=["commercio", "confesercenti", "dmo"],
)
def test_the_third_level_has_no_manager(ccnl: str, level: str) -> None:
    """11.7967 x 4 x 1.15 = 54.26, with no notice."""
    result = _run(ccnl, level, None, _K.WEEKDAY, before=40)

    assert _paid(result) == [Decimal("54.26")]
    assert _NOTICE not in {i.code for i in result.issues}


def test_the_manager_of_an_estate_agent() -> None:
    """The FIMAA agreement, art. 8, has no exception: 13.2951 x 4 x 1.15."""
    result = _run(
        _COMMERCIO, "2", _MANAGER, _K.WEEKDAY, before=40, subsector="agenti_immobiliari"
    )
    assert _paid(result) == [Decimal("61.16")]
    assert _NOTICE not in {i.code for i in result.issues}
