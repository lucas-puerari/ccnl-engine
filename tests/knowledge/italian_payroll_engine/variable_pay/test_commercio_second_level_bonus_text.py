"""Second-level pay of Commercio, against the 2026 text.

- Art. 6 (PDF p. 27): "Le erogazioni economiche di secondo livello sono
  variabili e non predeterminabili e non utili, ai fini di alcun istituto
  legale e contrattuale, ivi compreso, il trattamento di fine rapporto."
  A bonus of a company or territorial agreement is a ``BonusEvent``: it is
  paid and taxed in its month and stays out of the TFR base.
- Art. 13 (PDF p. 34): the elemento economico di garanzia "verrà erogato
  con la retribuzione di novembre 2017", to the workers in service on
  31/10/2017: a payment of 2017, before the window of the census.

Level 4 in March 2026: the TFR base is the month's pay, 1257.46 + 524.22 =
1781.68, with or without a bonus of 1000.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


def _bonus_and_tfr_base(
    kind: Literal["bonus", "productivity_bonus"],
) -> tuple[Decimal, object]:
    bonus = BonusEvent(date(2026, 3, 15), Decimal(1000), kind=kind)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(bonus,)),
        )
    )
    (earning,) = [i for i in result.pay_items if type(i).__name__ == "BonusEarning"]
    (tfr,) = [d for d in result.decisions if d.capability == "tfr"]
    return earning.amount, tfr.inputs["base"]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize("kind", ["bonus", "productivity_bonus"])
def test_a_second_level_bonus_stays_out_of_the_tfr(
    kind: Literal["bonus", "productivity_bonus"],
) -> None:
    """The bonus is paid whole; the TFR base stays the month's pay."""
    assert _bonus_and_tfr_base(kind) == (Decimal(1000), Decimal("1781.68"))
