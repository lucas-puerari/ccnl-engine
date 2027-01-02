"""Autoferrotranvieri: the EDR 2024 and the trattamento integrativo.

Intesa of 11 December 2024, p. 2: the EDR is "40 euro lordi mensili al
parametro 175 da riparametrare secondo la scala parametrale vigente (100-250)";
the trattamento integrativo is 40 euro a month with a company agreement on the
working time, "in caso di mancato raggiungimento dell'accordo, con decorrenza
1° gennaio 2026 [...] il 50%".  AGENS Tabella n. 1 prints the EDR of each
parameter (col. E.D.R. 2024) and 40 and 20 at every one of them.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("autoferrotranvieri-internavigatori")

_EDR = (
    "250:57.14 230:52.57 210:48.00 205:46.86 202:46.17 193:44.11 190:43.43 "
    "188:42.97 183:41.83 180:41.14 178:40.69 175:40.00 170:38.86 165:37.71 "
    "160:36.57 158:36.11 155:35.43 154:35.20 153:34.97 151:34.51 145:33.14 "
    "143:32.69 140:32.00 139:31.77 138:31.54 135:30.86 130:29.71 129:29.49 "
    "123:28.11 121:27.66 116:26.51 110:25.14 100:22.86"
)


def _run(level: str, choice: str | None = None) -> PeriodResult:
    # parameter 155 is reserved to the impiegati
    category = WorkerCategory.IMPIEGATO if level == "155" else WorkerCategory.OPERAIO
    return commercio_run(
        ccnl_id="autoferrotranvieri-internavigatori",
        level_code=level,
        category=category,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        employer=EmployerProfile(
            headcount=Headcount(80),
            options={} if choice is None else {"integrative_treatment": choice},
        ),
    )


@pytest.mark.parametrize(
    ("level", "amount"),
    [tuple(pair.split(":")) for pair in _EDR.split()],
    ids=[pair.split(":")[0] for pair in _EDR.split()],
)
def test_the_edr_of_each_parameter(level: str, amount: str) -> None:
    """40 x parameter / 175, as the table prints it."""
    assert amounts(_run(level), "allowance_EDR_2024") == [Decimal(amount)]


@pytest.mark.parametrize("level", ["100", "250"])
@pytest.mark.parametrize(
    ("choice", "amount"),
    [("company_agreement", "40.00"), ("no_agreement", "20.00")],
    ids=["agreement", "no-agreement"],
)
def test_the_integrative_treatment(level: str, choice: str, amount: str) -> None:
    """Flat at every parameter, whole with the agreement, half without."""
    assert amounts(_run(level, choice), "allowance_TRATT") == [Decimal(amount)]
