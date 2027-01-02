"""The premio di campagna of the Alimentari, Art. 51 ter (PDF p. 120).

FLAI text of the CCNL 2023-2027 (sha256
11792ad3df71999684bae85fea8aaf1e3d492d477043eecc78545b5f41db842c): "un
premio di campagna per i soli lavoratori stagionali addetti ai processi di
lavorazione e trasformazione del pomodoro e piselli freschi", by level from
142.57 (1S) to 61.99 (6) a month; a full month of July 2026 pays the whole
amount.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_ENGINE = PayrollEngine.bundled()


def _july(level: str, roles: frozenset[str]) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=7),
            payment_date=date(2026, 7, 31),
            employment=Employment(
                ccnl_id="alimentari-federalimentare",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                seniority=new_hire(),
                roles=roles,
                contract_type=FixedTerm(),
                employment_period=EmploymentPeriod(date(2026, 7, 1), date(2026, 9, 30)),
            ),
            employer=EmployerProfile(headcount=Headcount(80)),
            facts=PeriodFacts(regione="IT-72", comune_belfiore="F839"),
        )
    )


def _premium(level: str, roles: frozenset[str]) -> list[Decimal]:
    result = _july(level, roles)
    assert not [b for b in result.blockers if "roles" in b.detail]
    return [i.amount for i in result.pay_items if "PREMIO_CAMPAGNA" in i.item_id]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("level", "amount"), [("2", "102.28"), ("3A", "89.88"), ("6", "61.99")]
)
def test_the_seasonal_campaign_worker_takes_the_premium(
    level: str, amount: str
) -> None:
    """The amount of the level to the role, nothing without it."""
    assert _premium(level, frozenset({"stagionale_campagna"})) == [Decimal(amount)]
    assert _premium(level, frozenset()) == []


@pytest.mark.census("alimentari-federalimentare")
def test_the_premium_is_out_of_the_tfr_base() -> None:
    """Art. 73, p. 152: the closed list of the TFR base does not name it.

    Level 3A: (1746.84 + 525.83 + 10.33 + 95.26) / 13.5 = 176.17, less the
    0.50% of the 2468 of INPS pay, which holds the 89.88: 12.34, 163.83.
    """
    result = _july("3A", frozenset({"stagionale_campagna"}))
    assert [i.amount for i in result.pay_items if i.item_id.startswith("tfr_")] == [
        Decimal("163.83")
    ]
