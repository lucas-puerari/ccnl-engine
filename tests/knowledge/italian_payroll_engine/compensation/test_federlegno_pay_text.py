"""Federlegno piecework, home-work shares and confirmed apprentice cap."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PeriodFacts
from italian_payroll_engine.events import PieceworkEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    HomeWorkFacts,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "legno-arredamento-federlegno"
pytestmark = pytest.mark.census("legno-arredamento-federlegno")


def test_piecework_floor() -> None:
    """Art. 69 p. 105: €1,301.59 / 174 x 8 x 6.50% yields €3.89."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="AE1",
        month=10,
        events=(PieceworkEvent(date(2026, 10, 5), Decimal(8), Decimal(0)),),
    )
    assert paid(result, "_piecework_minimum") == Decimal("3.89")


def test_home_work_tariff_shares() -> None:
    """Art. 70 pp. 108-109: €1,000 tariff, €220 indirect pay, €74 TFR.

    Deduct 0.5% of €1,220, or €6.10, from the reserve: €67.90 remains.
    """
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="AE1",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(home_work=HomeWorkFacts(Decimal(1000))),
    )
    assert amounts(result, "base_salary") == [Decimal("1000.00")]
    assert amounts(result, "allowance_home_work_indirect") == [Decimal("220.00")]
    assert amounts(result, "tfr") == [Decimal("67.90")]


def test_confirmed_apprentice_cap() -> None:
    """Signed 2016 p. 31: the net ceiling includes tabular pay and seniority.

    €2,257.04 + €9.09 gross, with 9.49% vs 6.14% employee contributions:
    €2,266.13 x (9.49% - 6.14%) / (1 - 6.14%) = €80.88 less base pay.
    The firm has a second-level agreement: no guarantee element.
    """
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="AE4",
        category=WorkerCategory.IMPIEGATO,
        month=10,
        employer=EmployerProfile(headcount=Headcount(20), second_level_premium=True),
        employment_period=EmploymentPeriod(date(2023, 10, 1), None),
        contract_type=Apprentice(
            months_elapsed=36,
            hired_on_unemployment_benefit=False,
            training_ends_on=date(2026, 9, 30),
        ),
    )
    assert amounts(result, "base_salary") == [Decimal("1648.07")]


def test_injury_top_up_ceases_after_twelve_months() -> None:
    """Art. 75 B p. 41: after twelve months the employer adds zero to INAIL."""
    result = commercio_run(
        WorkInjuryEvent(date(2025, 11, 30), date(2026, 12, 8)),
        ccnl_id=_AGREEMENT,
        level_code="AE1",
        month=12,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["integration"] == Decimal(0)
    assert decision.inputs["indemnity_advanced"] == "yes"
