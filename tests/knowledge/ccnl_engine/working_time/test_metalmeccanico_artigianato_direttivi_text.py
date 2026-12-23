"""Metalmeccanico artigianato art. 22: no overtime pay to the funzioni direttive.

EBNA print of 2026 of the CCNL of 19 November 2024, PDF p. 120: "da dette norme
contrattuali sono esclusi i lavoratori con funzioni direttive per i quali la
durata dell'orario di lavoro, a causa delle caratteristiche dell'attività
esercitata, non è misurabile o predeterminabile. Per tali lavoratori è prevista
una indennità mensile di funzione pari a: Quadri € 70.00 Impiegati con funzioni
direttive € 50.00".  P. 149 gives the 70 to every worker of level 1Q and the 50
to those of level 1 with funzioni direttive.

Level 1 without them, March 2026: 2,080.91 a month over 173, 12.0284 an hour,
48.1135 for four, 60.14 with the 25%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.errors import MissingRequiredFactError
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_K = OvertimeKind


def _paid(
    level: str, kind: OvertimeKind, roles: frozenset[str] | None = frozenset()
) -> list[Decimal]:
    quadro = level == "1Q"
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanico-artigianato",
            level_code=level,
            category=WorkerCategory.QUADRO if quadro else WorkerCategory.IMPIEGATO,
            roles=roles,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(OvertimeEvent(date(2026, 3, 12), Decimal(4), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.parametrize(
    "kind",
    [_K.WEEKDAY, _K.SATURDAY, _K.REST_DAY, _K.HOLIDAY, _K.NIGHT, _K.NIGHT_HOLIDAY],
    ids=["weekday", "saturday", "rest-day", "holiday", "night", "night-holiday"],
)
@pytest.mark.parametrize(
    ("level", "roles"),
    [("1Q", None), ("1", frozenset({"funzioni_direttive"}))],
    ids=["quadro", "level-1-direttivo"],
)
def test_no_pay_past_the_normal_hours(
    level: str, roles: frozenset[str] | None, kind: OvertimeKind
) -> None:
    """Level 1Q by itself, level 1 by the role that gives the allowance."""
    assert _paid(level, kind, roles) == [Decimal("0.00")]


def test_level_one_without_the_duties_keeps_its_overtime() -> None:
    """The 25% of the article."""
    assert _paid("1", _K.WEEKDAY) == [Decimal("60.14")]


@pytest.mark.parametrize("kind", [_K.WEEKDAY, _K.REST_DAY], ids=["weekday", "rest-day"])
def test_level_one_needs_the_duties_stated(kind: OvertimeKind) -> None:
    """Without the roles nobody knows whether the article covers the worker."""
    with pytest.raises(MissingRequiredFactError, match="roles is not stated"):
        _paid("1", kind, None)
