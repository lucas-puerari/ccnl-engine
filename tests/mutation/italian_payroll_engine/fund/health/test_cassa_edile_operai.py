"""The Cassa Edile sums an operaio states in the INPS base (L. 153/1969 art. 12 c. 6).

March 2026, 173 hours.  A BilateralFundEvent of 20.00 withheld from the
operaio and 80.00 of the employer is a sum paid to the Cassa Edile (the
Edilcassa of Confapi Aniem, the Cassa Edile Artigiana of CNA, the Cassa
edile of the cooperatives): 15% of 100.00 = 15.00 joins the INPS base and
the worker's 20.00, withheld from a pay already in it, leaves it: 5.00 less.
Level 3 operaio: Confapi Aniem 2,398 to 2,393 (IVS 9.19%: 220.38 to 219.92),
CNA 2,415 to 2,410 (221.94 to 221.48), cooperatives 2,436 to 2,431 (223.87
to 223.41); the 2,415 are the 2,410.91 of gross, 15% of the 74.93 the run pays to
the Cassa by itself (11.24) and the 7.29 withheld out.
The impiegati are not enrolled with the Cassa: a level 7 impiegato's event adds
nothing (2,763, 2,814, 2,970), nor does one of a run that states no category.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.event.facade import BilateralFundEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.legal_scenario

_EVENT = BilateralFundEvent(
    event_date=date(2026, 3, 31),
    employee_amount=Decimal("20.00"),
    employer_amount=Decimal("80.00"),
)
_PMI = "edilizia-pmi-confapi-aniem"
_CNA = "edilizia-artigianato-cna"
_COOP = "edilizia-cooperative-ancpl"


def _run(
    ccnl_id: str,
    level: str,
    category: WorkerCategory | None,
    events: tuple[BilateralFundEvent, ...],
) -> PeriodResult:
    employment = Employment(
        ccnl_id=ccnl_id,
        level_code=level,
        category=category,
        seniority=SeniorityFact.since(
            date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )
    operaio = category is WorkerCategory.OPERAIO
    return regular_period(
        employment=employment,
        month=3,
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(Decimal(173)) if operaio else None,
        events=events,
    )


def _ivs_employee(result: PeriodResult) -> tuple[Decimal, Decimal]:
    (component,) = [
        c for c in result.contribution_breakdown.components if c.name == "ivs_employee"
    ]
    return component.base, component.amount


@pytest.mark.parametrize(
    ("ccnl_id", "without", "with_event"),
    [
        (_PMI, ("2398.00", "220.38"), ("2393.00", "219.92")),
        (_CNA, ("2415.00", "221.94"), ("2410.00", "221.48")),
        (_COOP, ("2435.00", "223.78"), ("2430.00", "223.32")),
    ],
    ids=["confapi-aniem", "cna", "ancpl"],
)
def test_an_operaio_event_adds_fifteen_percent(
    ccnl_id: str, without: tuple[str, str], with_event: tuple[str, str]
) -> None:
    """100.00 paid to the Cassa: 15.00 in, the worker's 20.00 out."""
    base = _ivs_employee(_run(ccnl_id, "3", WorkerCategory.OPERAIO, ()))
    stated = _ivs_employee(_run(ccnl_id, "3", WorkerCategory.OPERAIO, (_EVENT,)))

    assert base == (Decimal(without[0]), Decimal(without[1]))
    assert stated == (Decimal(with_event[0]), Decimal(with_event[1]))


@pytest.mark.parametrize(
    ("ccnl_id", "base"),
    [(_PMI, "2763.00"), (_CNA, "2814.00"), (_COOP, "2970.00")],
    ids=["confapi-aniem", "cna", "ancpl"],
)
def test_an_impiegato_event_adds_nothing(ccnl_id: str, base: str) -> None:
    """An impiegato is not enrolled with the Cassa Edile."""
    for events in ((), (_EVENT,)):
        result = _run(ccnl_id, "7", WorkerCategory.IMPIEGATO, events)
        assert _ivs_employee(result)[0] == Decimal(base)


@pytest.mark.parametrize("ccnl_id", [_PMI, _COOP])
def test_an_event_of_no_stated_category_adds_nothing(ccnl_id: str) -> None:
    """Levels of no category: the run is no operaio's, no share."""
    plain = _ivs_employee(_run(ccnl_id, "3", None, ()))[0]

    assert _ivs_employee(_run(ccnl_id, "3", None, (_EVENT,)))[0] == plain
