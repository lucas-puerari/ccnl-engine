"""The quota una tantum of the health funds, in the month of hiring.

- Pubblici esercizi FIPE art. 186 c. 3-4 (renewal 2024, p. 17): Fondo Est,
  "una quota una tantum pari a quindici euro per ciascun iscritto" for a
  full-time worker, "otto euro" for a part-timer, on top of the 12 EUR of
  the month; art. 153 c. 3: Qu.A.S., "La quota costitutiva una tantum è
  fissata in euro 340,00", on top of the months left of the year of the hiring
  (QuAS regulation art. 3): 380 x 7 / 12 = 221.67 for a quadro of 1 June 2026.
- Commercio art. 107 (2026 text, PDF p. 103): Qu.A.S., 247.90 EUR "da
  corrispondere una sola volta all'atto dell'iscrizione", 38 more from
  2009: 285.90 on top of 390 x 7 / 12 = 227.50; the worker the whole 56.00.
- Turismo Federalberghi art. 163 c. 5 (ipotesi 5 luglio 2024, p. 47): FAST,
  "All'atto dell'iscrizione è dovuta al fondo una quota costitutiva una
  tantum. A decorrere dal 1° luglio 2014, tale quota è pari a euro 15,00
  per ciascun lavoratore iscritto, a carico del datore di lavoro", on top of
  the 10 EUR of the month (c. 6); the worker pays 2.  Art. 144 c. 3 (p. 48):
  Qu.A.S., "La quota costitutiva una tantum a carico del datore di lavoro, da
  corrispondere all'atto della prima iscrizione del Quadro, è fissata in euro
  302,00, elevati a euro 340,00 a decorrere dal 1° gennaio 2009", on top of
  the same 221.67; hired the year before, 380 / 12 = 31.67 and no fee.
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
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_FIPE = "pubblici-esercizi-fipe-angem"
_COMMERCIO = "commercio-confcommercio"
_TURISMO = "turismo-federalberghi"


def _employer_share(
    ccnl_id: str,
    level: str,
    hired: date,
    fund: str,
    hours: int | None = None,
    joined: frozenset[str] | None = None,
) -> dict[str, Decimal]:
    weekly = None if hours is None else WeeklyHours(Decimal(hours))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                funds_joined_before=joined,
                weekly_hours=weekly,
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), contractual_funds=frozenset({fund, "ebt"})
            ),
        )
    )
    prefix = f"{fund}_2026-06-regular_"
    return {
        e.entry_id.removeprefix(prefix): e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith(prefix)
    }


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("hired", "hours", "employer"),
    [
        (date(2026, 6, 1), None, Decimal("27.00")),
        (date(2026, 6, 10), 20, Decimal("20.00")),
        (date(2026, 5, 4), None, Decimal("12.00")),
    ],
    ids=["full-time", "part-time", "hired-before"],
)
def test_the_fondo_est_fee_of_art_186(
    hired: date, hours: int | None, employer: Decimal
) -> None:
    """15 EUR, 8 for a part-timer, in the month of hiring only."""
    shares = _employer_share(_FIPE, "4", hired, "fondo_est", hours)

    assert shares["er"] == employer


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_quas_fee_of_art_153() -> None:
    """340 EUR on top of the seven twelfths of 380."""
    shares = _employer_share(_FIPE, "Qa", date(2026, 6, 1), "quas")

    assert shares["er"] == Decimal("561.67")


@pytest.mark.parametrize("ccnl", [_TURISMO, f"{_TURISMO}-alberghi-minori"])
@pytest.mark.parametrize(
    ("hired", "employer"),
    [(date(2026, 6, 1), Decimal("561.67")), (date(2025, 5, 4), Decimal("31.67"))],
    ids=["hired-in-june", "hired-before"],
)
def test_the_quas_fee_of_art_144(ccnl: str, hired: date, employer: Decimal) -> None:
    """340 EUR on top of the months of the year, in the month of hiring only."""
    assert _employer_share(ccnl, "A", hired, "quas")["er"] == employer


@pytest.mark.parametrize("ccnl", [_TURISMO, f"{_TURISMO}-alberghi-minori"])
def test_the_quas_fee_is_of_the_first_enrolment(ccnl: str) -> None:
    """A quadro already in owes 221.67: "All'atto della prima iscrizione"."""
    joined = frozenset({"quas"})
    shares = _employer_share(ccnl, "A", date(2026, 6, 1), "quas", joined=joined)
    assert shares["er"] == Decimal("221.67")


@pytest.mark.census("commercio-confcommercio")
def test_the_quas_fee_of_art_107() -> None:
    """285.90 EUR on top of seven twelfths of 390; the worker's 56 whole."""
    shares = _employer_share(_COMMERCIO, "Q", date(2026, 6, 1), "quas")

    assert shares == {
        "er": Decimal("513.40"),
        "solidarity": Decimal("51.34"),
        "emp": Decimal("56.00"),
    }


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("hired", "employer"),
    [(date(2026, 6, 1), Decimal("25.00")), (date(2026, 5, 4), Decimal("10.00"))],
    ids=["hired-in-june", "hired-before"],
)
def test_the_fast_fee_of_art_163(hired: date, employer: Decimal) -> None:
    """15 EUR on top of the 10 of the month, in the month of hiring only."""
    shares = _employer_share(_TURISMO, "4", hired, "fast")

    assert shares["er"] == employer
    assert shares["emp"] == Decimal("2.00")
