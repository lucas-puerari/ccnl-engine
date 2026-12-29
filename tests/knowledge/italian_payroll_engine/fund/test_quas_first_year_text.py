"""What QuAS charges in the year a quadro is enrolled.

Regolamento 2026 art. 3 (printed p. 8): "Limitatamente al primo anno di
iscrizione a QuAS, il contributo annuale deve essere versato interamente per la
parte di competenza del Quadro (€ 56,00), mentre è frazionabile quella a carico
dell'Azienda (€ 390,00) come descritto nella tabella in calce"; the same with
50.00 and 380.00 for the tourism agreements.  The table (p. 13) counts the
months from the one of the appointment up to its 15th day, from the next one
after it; from 16 December it prints 0 months, 0.00 of the firm and the whole
share of the quadro.  It rounds to the euro: the runs charge exact twelfths,
32.50 and 31.6666 a month.

The first employer of the year pays the year (guide of November 2026, p. 22:
"Il versamento del contributo annuale è a carico del primo datore di lavoro
presso cui i Quadri hanno prestato attività lavorativa nell'anno").
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
)
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_COMMERCIO = "commercio-confcommercio"
_NOTICE = "fund_year_paid_before_unknown"
_NOTHING = (Decimal(0), Decimal(0))
#: Level of the quadri and enrolment fee of each agreement.
_AGREEMENTS = {
    _COMMERCIO: ("Q", "285.90", "56.00"),
    "dmo-federdistribuzione": ("Q", "340.00", "56.00"),
    "ortofrutticoli-agrumari": ("Q", "0.00", "56.00"),
    "pubblici-esercizi-fipe-angem": ("Qa", "340.00", "50.00"),
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva": ("Qb", "340.00", "50.00"),
    "agenzie-viaggio-fiavet": ("QA", "340.00", "50.00"),
    "turismo-federalberghi": ("A", "340.00", "50.00"),
    "turismo-federalberghi-alberghi-minori": ("B", "340.00", "50.00"),
}
_EMPLOYER = EmployerProfile(
    headcount=Headcount(20), contractual_funds=frozenset({"ebt", "quas"})
)


def _run(
    ccnl_id: str, hired: date, month: int, paid: frozenset[str] | None = None
) -> PeriodResult:
    return commercio_run(
        month=month,
        ccnl_id=ccnl_id,
        level_code=_AGREEMENTS[ccnl_id][0],
        employment_period=EmploymentPeriod(hired),
        employer=_EMPLOYER,
        funds_paid_this_year=paid,
    )


def _shares(result: PeriodResult) -> tuple[Decimal, Decimal]:
    """Return the shares of the firm and of the worker.

    Returns:
        The two amounts of the run, zero for one not posted.
    """
    items = {i.item_id: i.amount for i in result.pay_items}
    firm, worker = (
        sum((v for k, v in items.items() if k.startswith("quas_") and k.endswith(s)), 0)
        for s in ("_er", "_emp")
    )
    return Decimal(firm), Decimal(worker)


@pytest.mark.parametrize(
    ("ccnl_id", "firm"),
    [
        (ccnl_id, "325.00" if share == "56.00" else "316.67")
        for ccnl_id, (_, _, share) in _AGREEMENTS.items()
    ],
    ids=list(_AGREEMENTS),
)
def test_the_table_for_a_hiring_of_10_march(ccnl_id: str, firm: str) -> None:
    """10 months of 390 or 380, the worker whole; nothing more in April."""
    _, fee, worker = _AGREEMENTS[ccnl_id]
    hired = date(2026, 3, 10)

    assert _shares(_run(ccnl_id, hired, 3)) == (
        Decimal(firm) + Decimal(fee),
        Decimal(worker),
    )
    assert _shares(_run(ccnl_id, hired, 4)) == _NOTHING


@pytest.mark.parametrize(
    ("hired", "firm"),
    [
        (date(2026, 1, 1), "390.00"),
        (date(2026, 1, 15), "390.00"),
        (date(2026, 1, 16), "357.50"),
        (date(2026, 3, 20), "292.50"),
        (date(2026, 6, 15), "227.50"),
        (date(2026, 6, 16), "195.00"),
        (date(2026, 12, 15), "32.50"),
        (date(2026, 12, 16), "0.00"),
        (date(2026, 12, 31), "0.00"),
    ],
    ids=str,
)
def test_the_day_of_the_hiring_counts_the_month(hired: date, firm: str) -> None:
    """The 15th counts its month, the 16th does not; the worker owes 56.00."""
    assert _shares(_run("ortofrutticoli-agrumari", hired, hired.month)) == (
        Decimal(firm),
        Decimal("56.00"),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "shares"),
    [
        (ccnl_id, ("32.50", "4.67") if share == "56.00" else ("31.67", "4.17"))
        for ccnl_id, (_, _, share) in _AGREEMENTS.items()
    ],
    ids=list(_AGREEMENTS),
)
def test_a_quadro_of_an_earlier_year_owes_a_twelfth(
    ccnl_id: str, shares: tuple[str, str]
) -> None:
    """Hired on 10 March 2025: March 2026 is charged as any other month."""
    result = _run(ccnl_id, date(2025, 3, 10), 3)

    assert _shares(result) == tuple(map(Decimal, shares))
    assert _NOTICE not in {i.code for i in result.issues}


def test_the_first_year_leaves_the_base_of_the_irpef() -> None:
    """The 56.00 withheld is deducted whole in the month of the hiring."""
    hired = date(2026, 3, 1)
    paid = _run("ortofrutticoli-agrumari", hired, 3)
    before = _run(
        "ortofrutticoli-agrumari",
        hired,
        3,
        paid=frozenset({"quas"}),
    )

    taxable, whole = (r.closing_state.cash.earnings.taxable for r in (paid, before))
    assert whole - taxable == Decimal("56.00")


@pytest.mark.parametrize(
    ("paid", "shares", "noticed"),
    [
        (None, ("567.50", "56.00"), True),
        (frozenset(), ("567.50", "56.00"), False),
        (frozenset({"quas"}), ("0", "0"), False),
    ],
    ids=["not-stated", "no", "yes"],
)
def test_the_first_employer_of_the_year_pays_it(
    paid: frozenset[str] | None, shares: tuple[str, str], *, noticed: bool
) -> None:
    """Hired on 15 June 2026: 7 x 32.50 with the 340.00 of the fee, or nothing."""
    result = _run("dmo-federdistribuzione", date(2026, 6, 15), 6, paid)

    assert _shares(result) == tuple(map(Decimal, shares))
    assert (_NOTICE in {i.code for i in result.issues}) is noticed


@pytest.mark.parametrize("ccnl_id", list(_AGREEMENTS))
def test_a_second_employer_of_the_year_owes_nothing(ccnl_id: str) -> None:
    """No share and no fee of the enrolment, in any agreement."""
    result = _run(ccnl_id, date(2026, 6, 15), 6, frozenset({"quas"}))

    assert _shares(result) == _NOTHING


@pytest.mark.parametrize("month", [3, 4])
def test_a_firm_that_does_not_pay_owes_the_element(month: int) -> None:
    """37.00 a month in the first year too, and nothing of the fund."""
    result = commercio_run(
        month=month,
        level_code="Q",
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset({"ebt"})
        ),
    )

    assert _shares(result) == _NOTHING
    assert amounts(result, "allowance_quas_element") == [Decimal("37.00")]


def test_the_element_in_the_thirteenth_of_the_first_year() -> None:
    """The extra month of a firm that does not pay still holds the 37.00."""
    result = commercio_run(
        run=PayrollRun.thirteenth(2026, 12),
        month=12,
        level_code="Q",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset({"ebt"})
        ),
    )

    assert Decimal("37.00") in amounts(result, "allowance_quas_element")


def _year(
    level: str, period: EmploymentPeriod, *changes: EmploymentChange
) -> dict[int, tuple[Decimal, Decimal]]:
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=_COMMERCIO,
                level_code=level,
                seniority=SeniorityFact.since(
                    period.started_on, SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                contract_type=Permanent(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                employment_period=period,
            ),
            employer=_EMPLOYER,
            current_year=employment_only(),
            employment_changes=changes,
        )
    )
    charged = [(r.run.month, _shares(r)) for r in year.period_results if r.run]
    months = [month for month, shares in charged if any(shares)]
    assert len(months) == len(set(months)), "a month charged by two runs"
    return {month: shares for month, shares in charged if any(shares)}


def test_who_leaves_in_the_first_year_owes_no_more() -> None:
    """10 March to 30 June: 325.00 + 285.90 and 56.00 in March, then nothing."""
    period = EmploymentPeriod(
        date(2026, 3, 10), date(2026, 6, 30), TerminationCause.RESIGNATION
    )

    assert _year("Q", period) == {3: (Decimal("610.90"), Decimal("56.00"))}


def test_who_is_hired_and_leaves_in_the_same_month() -> None:
    """10 to 25 March: charged once over all the runs of the month."""
    period = EmploymentPeriod(
        date(2026, 3, 10), date(2026, 3, 25), TerminationCause.RESIGNATION
    )

    assert _year("Q", period) == {3: (Decimal("610.90"), Decimal("56.00"))}


@pytest.mark.parametrize(
    ("promoted", "firm"),
    [(date(2026, 5, 1), "260.00"), (date(2026, 5, 20), "227.50")],
    ids=["1-may", "20-may"],
)
def test_who_becomes_a_quadro_in_the_year(promoted: date, firm: str) -> None:
    """In service since 2020: 8 months from 1 May, 7 from the 20th."""
    charged = _year(
        "1",
        EmploymentPeriod(date(2020, 1, 1)),
        EmploymentChange(promoted, level_code="Q"),
    )

    assert charged == {5: (Decimal(firm), Decimal("56.00"))}
