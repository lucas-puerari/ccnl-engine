"""Fondo ASTER in the CCNL Turismo Confesercenti of 22 July 2024, art. 169.

CNEL 246905, pp. 123-124: "devono essere iscritti i lavoratori dipendenti,
inclusi gli apprendisti", "a tempo indeterminato [...] ad esclusione dei quadri".

- C. 5: "12,00 euro mensili, per dodici mensilità, a carico del datore di
  lavoro"; "da gennaio 2027 [...] incrementato di tre euro": 15.00.
- Cc. 3-4: "all'atto dell'iscrizione" 15.00 euro in full time and "otto euro" in
  part time.  Hired in March 2026: 12.00 + 15.00 = 27.00 and 12.00 + 8.00 = 20.00.
- C. 8: a fixed term longer than three months joins on the worker's request.
- C. 12: "un elemento distinto della retribuzione non assorbibile di importo pari
  ad euro 16,00 lordi, da corrispondere per 14 mensilità e che rientra nella
  retribuzione, di cui all'articolo 155": 16.00 in the month and in the 13th.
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
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)

pytestmark = pytest.mark.census("turismo-confesercenti")

_ASTER = frozenset({"aster"})


def _aster(
    year: int = 2026,
    *,
    run: PayrollRun | None = None,
    level: str = "4",
    hired: date = date(2025, 1, 1),
    contract: Permanent | FixedTerm | Apprentice | None = None,
    hours: str | None = None,
    paid: frozenset[str] = _ASTER,
    opt_ins: frozenset[str] = frozenset(),
) -> dict[str, Decimal]:
    """Return the amounts of ASTER in March, or in ``run``, by item.

    Returns:
        ``er`` the contribution of the employer, ``element`` the pay in its place.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(year, 3),
            payment_date=date(year, run.month if run else 3, 27),
            employment=Employment(
                ccnl_id="turismo-confesercenti",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                fund_opt_ins=opt_ins,
                weekly_hours=WeeklyHours(Decimal(hours)) if hours else None,
                full_time_weekly_hours=WeeklyHours(Decimal(40)) if hours else None,
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=paid),
            facts=PeriodFacts(),
        )
    )
    items = {i.item_id: i.amount for i in result.pay_items if "aster_" in i.item_id}
    return {
        "element" if "element" in k else k.rsplit("_", 1)[1]: v
        for k, v in items.items()
        if not k.endswith("solidarity")
    }


@pytest.mark.parametrize(
    ("year", "due"), [(2026, "12.00"), (2027, "15.00")], ids=["2026", "2027"]
)
def test_the_contribution_of_art_169(year: int, due: str) -> None:
    """All of the employer, nothing withheld."""
    assert _aster(year) == {"er": Decimal(due)}


@pytest.mark.parametrize(
    ("hours", "due"), [(None, "27.00"), ("20", "20.00")], ids=["full-time", "part-time"]
)
def test_the_fee_at_the_hiring(hours: str | None, due: str) -> None:
    """The month of the hiring has the contribution and the fee."""
    assert _aster(hired=date(2026, 3, 1), hours=hours) == {"er": Decimal(due)}


def test_an_apprentice_is_enrolled() -> None:
    """C. 2: "inclusi gli apprendisti"."""
    assert _aster(contract=Apprentice(months_elapsed=15)) == {"er": Decimal("12.00")}


def test_a_quadro_is_not() -> None:
    """C. 3: "ad esclusione dei quadri"."""
    assert _aster(level="QA") == {}


@pytest.mark.parametrize(
    ("opt_ins", "due"), [(frozenset(), {}), (_ASTER, {"er": Decimal("12.00")})]
)
def test_a_fixed_term_joins_on_request(
    opt_ins: frozenset[str], due: dict[str, Decimal]
) -> None:
    """C. 8: a term of a year, without the request and with it."""
    term = FixedTerm(renewals=0, term_ends_on=date(2026, 12, 31))

    assert _aster(hired=date(2026, 1, 1), contract=term, opt_ins=opt_ins) == due


def test_the_element_of_an_employer_that_does_not_pay() -> None:
    """C. 12: 16.00 of pay in place of the contribution."""
    assert _aster(paid=frozenset()) == {"element": Decimal("16.00")}


def test_the_element_is_paid_with_the_thirteenth() -> None:
    """C. 12: "per 14 mensilità"."""
    run = PayrollRun.thirteenth(2026, 12)

    assert _aster(run=run, paid=frozenset()) == {"element": Decimal("16.00")}
