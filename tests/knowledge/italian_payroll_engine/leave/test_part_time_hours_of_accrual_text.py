"""Ferie of a part-time worker at the hours of the months they matured in.

Commercio (text of 2026, PDF 5701a97dd706), art. 94, p. 96, on "i lavoratori a
tempo parziale": "La retribuzione relativa va commisurata alla prestazione di
lavoro ordinario riferita al periodo di maturazione delle ferie."  The same
words are in DMO (art. 83), Confesercenti (art. 92), Studi professionali
(art. 49), CED (art. 96) and FIAIP (art. 71).

Commercio, level 4, minimo and contingenza of 2026, the day the month over 26.
Before the rule a day took the pay in force when it was taken.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

_FERIE = LeaveBucket.FERIE
_HIRED = date(2026, 1, 1)


def _november(ccnl_id: str, level: str, held: int, hours: int, year: int) -> Decimal:
    """Take ten of twenty days in November, matured at ``held`` hours of 40.

    Returns:
        What the run adds to the pay in force, zero without an item.
    """
    balance = LeaveBalance(
        _FERIE,
        year,
        Decimal(240),
        Decimal(0),
        hours_twelfths=Decimal(240) * held / 40,
    )
    state = fresh_tax_year(2026)
    state = replace(
        state, accrual=replace(state.accrual, leave=LeaveAccount((balance,)))
    )
    result: PeriodResult = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 11),
            payment_date=date(2026, 11, 28),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                events=(LeaveTakenEvent(date(2026, 11, 9), _FERIE, Decimal(10)),)
            ),
            opening_state=state,
        )
    )
    items = [i.amount for i in result.pay_items if i.item_id.startswith("leave_hours")]
    return sum(items, Decimal(0))


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("held", "hours", "year", "paid"),
    [
        pytest.param(40, 20, 2025, "349.76", id="full-time-days-at-half-time"),
        pytest.param(20, 30, 2025, "-174.88", id="half-time-days-at-30-hours"),
        pytest.param(20, 40, 2025, "-349.76", id="half-time-days-at-full-time"),
        pytest.param(20, 20, 2025, "0", id="the-same-hours"),
        pytest.param(40, 20, 2026, "349.76", id="full-time-days-of-the-year"),
        pytest.param(20, 40, 2026, "-349.76", id="half-time-days-of-the-year"),
    ],
)
def test_ten_days_of_commercio(held: int, hours: int, year: int, paid: str) -> None:
    """On top of the pay in force: 1,292.46 + 524.22 + 2.07 = 1,818.75, / 26.

    From full to half time 10 x 69.95 x 0.5 = 349.76; from 20 to 30 hours
    10 x 69.95 x (0.5 - 0.75). November credits 26 / 12 days at 20 hours,
    but this does not dilute the value of the older days of the same year.
    """
    added = _november("commercio-confcommercio", "4", held, hours, year)

    assert added == Decimal(paid)


@pytest.mark.parametrize(
    ("ccnl_id", "article"),
    [
        pytest.param("commercio-confcommercio", "Art. 94"),
        pytest.param("dmo-federdistribuzione", "Art. 83"),
        pytest.param("terziario-confesercenti", "Art. 92"),
        pytest.param("studi-professionali-confprofessioni", "Articolo 49"),
        pytest.param("ced-assoced", "Art. 96"),
        pytest.param("agenti-immobiliari-fiaip", "Art. 71"),
    ],
)
def test_the_clause_of_the_six_agreements(ccnl_id: str, article: str) -> None:
    """On the part-time workers alone, with the words of the text."""
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.leave_rules is not None
    clause = work.leave_rules.period_hours

    assert clause is not None
    assert clause.part_time_only
    assert clause.provenance is not None
    assert clause.provenance.location is not None
    assert (clause.provenance.location.section or "").startswith(article)
    assert "periodo di maturazione delle ferie" in (
        clause.provenance.location.quote or ""
    )


@pytest.mark.parametrize(
    "ccnl_id",
    ["commercio-confcommercio", "dmo-federdistribuzione", "terziario-confesercenti"],
)
@pytest.mark.parametrize("level", ["OV1", "OV2"])
def test_the_sales_operators_follow_the_same_clause(ccnl_id: str, level: str) -> None:
    """Art. 8 of their protocol: "La disciplina sul part-time si applica".

    Commercio 2026, PDF p. 495; Confesercenti 2019, p. 354; DMO 2025, p. 73.
    """
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    clause = work.leave_rules_by_level[level].period_hours

    assert clause is not None
    assert clause.part_time_only


def test_ten_days_of_a_sales_operator() -> None:
    """OV2 of Commercio, days of 2025 matured at 40 hours and taken at 20.

    1,022.70 + 526.11 + 2.07 = 1,550.88, / 26 = 59.65: ten days at half the
    hours leave out five full-time ones, 298.25.
    """
    added = _november("commercio-confcommercio", "OV2", 40, 20, 2025)

    assert added == Decimal("298.25")


@pytest.mark.census("dmo-federdistribuzione")
@pytest.mark.parametrize(
    ("level", "paid"), [pytest.param("IV", "349.76"), pytest.param("OV2", "298.25")]
)
def test_ten_days_of_a_seller_and_an_operator_of_dmo(level: str, paid: str) -> None:
    """Art. 83 c. 1 (p. 30), and art. 8 of the protocol (p. 73) for OV2.

    Matured at 40 hours and taken at 20.  Level IV: 1,292.46 + 524.22 + 2.07 =
    1,818.75, / 26 x 10 x 0.5 = 349.76.  OV2: 1,022.70 + 526.11 + 2.07 =
    1,550.88, / 26 x 10 x 0.5 = 298.25.
    """
    added = _november("dmo-federdistribuzione", level, 40, 20, 2025)

    assert added == Decimal(paid)
