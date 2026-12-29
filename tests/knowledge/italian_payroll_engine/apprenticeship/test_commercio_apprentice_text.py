"""Commercio Confcommercio arts. 54-57 and 65, the apprentice (2026 text).

- art. 54 (PDF p. 74): two levels below the destination in the first half,
  one in the second; the sixth level at the seventh in the first half (the
  second half read at the sixth, the worker-favourable reading);
- art. 65 (PDF p. 79): 36 months for levels II-V, 24 for VI;
- art. 55 (PDF p. 75): 60% for the first three days of six illnesses a
  year and 60% of the employer on a hospital stay, after the probation;
- art. 57 (PDF p. 75): apprentices enrolled in Fondo EST, 13 EUR a month
  of the employer and 2 of the worker (art. 106, PDF p. 101).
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
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_CCNL = load_ccnl("commercio-confcommercio")
_HIRED = date(2025, 1, 1)


@pytest.mark.census("commercio-confcommercio")
def test_the_tracks_of_arts_54_and_65() -> None:
    """Length and levels below the destination from each month, by track."""
    tracks = {
        t.name: (
            t.training_months,
            [(p.months_from, p.levels_below) for p in t.periods],
        )
        for t in _CCNL.apprenticeship
        if isinstance(t, ApprenticeshipUnderClassification)
        and t.name in {"livelli_2_5", "livello_6"}
    }

    assert tracks == {
        "livelli_2_5": (36, [(0, 2), (18, 1)]),
        "livello_6": (24, [(0, 1), (12, 0)]),
    }


@pytest.mark.census("commercio-confcommercio")
def test_the_sickness_of_art_55() -> None:
    """The apprentice's own rules in place of the qualified worker's."""
    rules = (
        None if _CCNL.work_rules is None else _CCNL.work_rules.apprentice_sickness_rules
    )
    assert rules is not None
    assert rules.carenza_by_event is not None

    assert (
        rules.carenza_integration_rate,
        rules.full_pay_integration_rate,
        rules.carenza_by_event.from_event,
        rules.hospital_employer_share,
        rules.after_probation,
    ) == (Decimal("0.6"), Decimal(0), 7, Decimal("0.6"), True)


@pytest.mark.census("commercio-confcommercio")
def test_the_fondo_est_of_art_57() -> None:
    """An apprentice to level IV, June 2026: 13 + 1.30 solidarity, 2 EUR."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Apprentice(months_elapsed=17, track="livelli_2_5"),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(60), contractual_funds=frozenset({"fondo_est"})
            ),
        )
    )
    entries = {
        e.entry_id.removeprefix("fondo_est_").split("_")[-1]: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("fondo_est_")
    }

    assert entries == {
        "er": Decimal("13.00"),
        "solidarity": Decimal("1.30"),
        "emp": Decimal("2.00"),
    }
