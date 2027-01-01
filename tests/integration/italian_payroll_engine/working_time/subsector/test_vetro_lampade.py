"""Vetro chapter XVII: the lampade e display have their own art. 19.

CNEL 135749 pp. 189-190 (the same in CNEL 192160 p. 188): "a) dalla 41ma
alla 48ma ora settimanale (su minimo tabellare e indennità contingenza) 20%
b) oltre la 48ma ora settimanale 26%", "2) lavoro straordinario notturno
(feriale) 50% 3) lavoro straordinario notturno (festivo) 65% 4) lavoro
notturno non compreso in turni avvicendati 38% 5) lavoro in giorni festivi
60%"; "la maggiore assorbe la minore".  The general art. 19 (p. 91: 18%,
22%, 30%, 50%, 55%, 65%) stays with Tabella A and the other sub-sectors.

LD_C, June 2026, 1.939,82 a month over 173: 11.2128 an hour.  Four
hours of weekday overtime of a new hire pay 4 x 11.2128 x 1.20 = 53.82.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_VETRO = "vetro-meccanizzato-assovetro"
_DAY = date(2026, 6, 10)


def _overtime_pay(seniority: SeniorityFact) -> Decimal:
    result = regular_period(
        employment=Employment(
            ccnl_id=_VETRO,
            level_code="LD_C",
            seniority=seniority,
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        month=6,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lampade_display"),
        current_year=employment_only(),
        events=(OvertimeEvent(_DAY, Decimal(4)),),
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    return item.amount


def test_a_lampade_worker_is_paid_twenty_percent() -> None:
    """53.82 for four weekday hours of a new hire, not 18%."""
    assert _overtime_pay(new_hire()) == Decimal("53.82")


def test_the_twenty_percent_leaves_the_increments_out() -> None:
    """Two increments of LD_C: the hour on minimo and increments, the 20% on minimo."""
    two = SeniorityFact(
        months=60, as_of=date(2026, 1, 1), source=SenioritySource.EMPLOYER_RECORDS
    )
    ccnl = load_ccnl(_VETRO)
    increment = ccnl.parameters.seniority_increments.amount_by_level["LD_C"]
    amount = increment.value_at(_DAY)
    assert amount is not None
    minimo = Decimal("1939.82")
    hour = (minimo + 2 * amount) / 173
    premium = minimo / 173 * Decimal("0.20")
    expected = (4 * (hour + premium)).quantize(Decimal("0.01"))
    assert _overtime_pay(two) == expected
