"""Logistica art. 32 B, the damages charged to the worker (pp. 50-51).

Testo unico of 25 September 2025 (PDF 99d743d09249), read on the page image:

- c) and e): the whole damage up to 1,000 EUR, past it 75% up to 5,000;
- d): a vehicle over 35 q, 3,000 and 15,000;
- all of it "nei casi di dolo o colpa grave";
- a vehicle up to 35 q: the first damage of the year "non sarà addebitato", the
  second "nella misura del 65%";
- "rate mensili [...] la cui somma non dovrà superare 1/5 della retribuzione
  base lorda mensile", the rest at the end "dalle competenze di fine rapporto";
- c. 13: under 1,000 EUR, signed for before the union, 75%.

Driver C3 in June 2026, minimo 1,971.61: a fifth is 394.32.  Staff of level 3,
1,916.84: 383.37.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    DamageClaim,
    DamagedThing,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PersonalWithholding,
    PersonalWithholdingKind,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)
_HEAVY = DamageClaim(DamagedThing.HEAVY_VEHICLE, gross_fault=False)
_LIGHT = DamageClaim(DamagedThing.LIGHT_VEHICLE, gross_fault=False, event_in_year=3)


def _damage(cost: str, claim: DamageClaim, name: str = "a") -> PersonalWithholding:
    return PersonalWithholding(
        name,
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 6, 1),
        date(2026, 6, 1),
        Decimal(cost),
        damage=claim,
    )


def _june(
    *damages: PersonalWithholding,
    ccnl_id: str = "logistica-trasporto-confetra-viaggiante",
    ended: date | None = None,
) -> PeriodResult:
    """Run June 2026 of a C3 driver, or of an impiegato of level 3.

    Returns:
        The result of the run.
    """
    driver = ccnl_id.endswith("viaggiante")
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="C3" if driver else "3",
                category=WorkerCategory.OPERAIO if driver else WorkerCategory.IMPIEGATO,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, ended),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                personal_withholdings=damages,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )


def _charged(cost: str, claim: DamageClaim) -> tuple[object, Decimal | None]:
    """Return the sum charged for a damage and what June withholds of it.

    Returns:
        The two amounts of the decision.
    """
    made = next(
        d for d in _june(_damage(cost, claim)).decisions if "withholding_id" in d.inputs
    )
    return made.inputs["residual_before"], made.amount


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_charge_by_the_vehicle() -> None:
    """10,000 EUR: 7,500 over 35 q, 5,000 up to it; 3,000 and 1,000 whole."""
    fifth = Decimal("394.32")
    gross = replace(_HEAVY, gross_fault=True)
    insured = replace(_LIGHT, excess=Decimal(2000))

    assert _charged("10000", _HEAVY) == (Decimal(7500), fifth)
    assert _charged("25000", _HEAVY) == (Decimal(15000), fifth)
    assert _charged("3000", _HEAVY) == (Decimal(3000), fifth)
    assert _charged("25000", gross) == (Decimal(25000), fifth)
    assert _charged("10000", _LIGHT) == (Decimal(5000), fifth)
    assert _charged("1000", _LIGHT) == (Decimal(1000), fifth)
    assert _charged("10000", insured) == (Decimal(1500), fifth)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_first_damages_of_the_year() -> None:
    """2,000 EUR to a van: nothing, then 1,300, then 1,500."""
    first = _june(_damage("2000", replace(_LIGHT, event_in_year=1)))

    assert not [i for i in first.pay_items if "withholding" in i.item_id]
    assert "damage_not_charged" in {i.code for i in first.issues}
    assert _charged("2000", replace(_LIGHT, event_in_year=2))[0] == Decimal(1300)
    assert _charged("2000", _LIGHT)[0] == Decimal(1500)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_end_takes_the_rest() -> None:
    """1,500 EUR left on 30 June come out of the dues of the end."""
    result = _june(_damage("2000", _LIGHT), ended=date(2026, 6, 30))
    made = next(d for d in result.decisions if "withholding_id" in d.inputs)

    assert made.amount == Decimal(1500)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_small_damage_signed_for() -> None:
    """800 EUR at 75%: 600; of 1,000 the clause says nothing."""
    signed = replace(_LIGHT, acknowledged=True)

    assert _charged("800", signed)[0] == Decimal(600)
    assert _charged("1000", signed)[0] == Decimal(1000)


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_staff_pays_a_fifth_of_the_minimo() -> None:
    """Two damages of 300 EUR: 300 and 83.37 of the 383.37 of the month."""
    other = DamageClaim(DamagedThing.OTHER, gross_fault=False)
    result = _june(
        _damage("300", other),
        _damage("300", other, "b"),
        ccnl_id="logistica-trasporto-confetra",
    )

    assert [d.amount for d in result.decisions if "withholding_id" in d.inputs] == [
        Decimal(300),
        Decimal("83.37"),
    ]
