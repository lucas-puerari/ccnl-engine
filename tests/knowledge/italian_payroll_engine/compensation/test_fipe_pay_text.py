"""Pubblici esercizi FIPE: pay, extra months, seniority and notice (2018 text).

Read on the signed scan of 8 February 2018 and its text reproduction:

- art. 159: the daily pay is the monthly pay over 26, "a tutti i fini
  contrattuali"; art. 160: the hourly pay over 172 (40 hours a week) or
  190 (44 hours);
- art. 182: six scatti every four years, a fixed amount by level (IV
  33.05, VII 30.47 EUR);
- art. 183: the tredicesima is a month of the pay "in atto", the scatti
  included; art. 184: the quattordicesima excludes "gli scatti di
  anzianità maturati";
- art. 208: the notice by level and years of service (up to 5, up to 10,
  beyond), the same for dismissal and resignation.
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
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_ID = "pubblici-esercizi-fipe-angem"
_CCNL = load_ccnl(_ID)


def _entries(run: PayrollRun, level: str, hired: date) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, 12, 15),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return {
        e.entry_id.rsplit("_", 1)[0]: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith(("cash_earnings", "seniority"))
    }


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_divisors_of_arts_159_and_160() -> None:
    """26 days, 172 hours, 190 hours for a 44-hour week."""
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    assert rules.time_supplements is not None

    assert rules.absence_rules.daily_divisor_method == "by_26"
    assert _CCNL.parameters.hourly_divisor is not None
    assert _CCNL.parameters.hourly_divisor.value_at(date(2026, 6, 1)) == 172
    assert [
        (d.weekly_hours, d.divisor) for d in rules.time_supplements.week_divisors
    ] == [(Decimal(44), Decimal(190))]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("4", date(2015, 1, 1), Decimal("66.10")),
        ("4", date(1990, 1, 1), Decimal("198.30")),
        ("7", date(1990, 1, 1), Decimal("182.82")),
    ],
)
def test_the_scatti_of_art_182(level: str, hired: date, amount: Decimal) -> None:
    """Two scatti from 2015 by June 2026; six at most."""
    entries = _entries(PayrollRun.regular(2026, 6), level, hired)

    assert entries["seniority"] == amount


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_extra_months_of_arts_183_and_184() -> None:
    """The 13th carries the scatti, the 14th does not."""
    hired = date(2015, 1, 1)
    june = _entries(PayrollRun.regular(2026, 6), "4", hired)
    thirteenth = _entries(PayrollRun.thirteenth(2026, 12), "4", hired)
    fourteenth = _entries(PayrollRun.fourteenth(2026, 6), "4", hired)

    assert thirteenth == june
    assert fourteenth == {"cash_earnings": june["cash_earnings"]}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_notice_of_art_208() -> None:
    """Months or days by level and band of service, both causes."""
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.notice is not None
    terms = {
        (b.levels, b.up_to_months): (b.months, b.days)
        for b in rules.notice.bands
        if set(b.causes) == {"dismissal", "resignation"}
    }

    assert terms == {
        (("Qa", "Qb"), 60): (4, 0),
        (("Qa", "Qb"), 120): (5, 0),
        (("Qa", "Qb"), None): (6, 0),
        (("1",), 60): (2, 0),
        (("1",), 120): (3, 0),
        (("1",), None): (4, 0),
        (("2", "3"), 60): (1, 0),
        (("2", "3"), 120): (0, 45),
        (("2", "3"), None): (2, 0),
        (("4", "5"), 60): (0, 20),
        (("4", "5"), 120): (0, 30),
        (("4", "5"), None): (0, 45),
        (("6s", "6", "7"), 60): (0, 15),
        (("6s", "6", "7"), 120): (0, 20),
        (("6s", "6", "7"), None): (0, 20),
    }
    assert len(rules.notice.bands) == len(terms)
