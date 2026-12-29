"""Prevedi of a worker hired from 1 October 2025, industria and artigianato.

Accord of 4 July 2025 (ANCE, ANAEPA Confartigianato, CNA Costruzioni, FIAE
Casartigiani, CLAAI Edilizia, FENEAL, FILCA, FILLEA) and addendum of 15 July
2025 (testo coordinato ANCE of 24 March 2026, PDF pp. 328-329).

- Points 1 and 2: the contribution is owed "solo per i rapporti di lavoro che
  abbiano una durata superiore a tre mesi", "la frazione di mese inferiore a 15
  giorni non va considerata"; the fourth month pays "anche quello relativo ai
  primi tre mesi".
- Point 3 and tables A and B: an employment of up to three months ends with a
  gross sum, by month (impiegati) or by ordinary hour, to the euro and net to
  the Cassa Edile (operai), which "non ha incidenza su alcun istituto
  retributivo, ivi compreso il trattamento di fine rapporto".
- Point 4: not for who already paid more into Prevedi in an earlier job.
- Addendum: "per i lavoratori assunti a partire dal 1° ottobre 2025", three
  months exactly included.

ANCE impiegato of level 3, 13.00 a month.  Hired on 1 October 2025: nothing to
December, tredicesima included; January 2026 pays 13.00 x 4 and the three ratei
of the tredicesima, 3.25: 55.25.  Hired on the 20th, 12 days, October does not
count: February pays 52.00 and two ratei, 2.17: 54.17.  Hired on the 17th, 15
days, it counts for the contribution and not for the ratei, which need more
than 15: January pays 54.17 too.

Hired on 1 November and ended on 31 January or 14 February 2026, three months:
10.40 x 3 = 31.20.  Ended on 15 February, four: 52.00, two ratei of 2025
(2.17), one of the tredicesima (1.08) and three of the premio annuo (3.25) of
the end: 58.50, and no sum.

ANCE operaio of level 2, 160 hours a month: 0.0801 x 160 = 12.82, 13 a month,
52 in January; ended on 31 December 0.060876 x 480 = 29.22, 29.
"""

from __future__ import annotations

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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = [
    pytest.mark.census("edilizia-ance"),
    pytest.mark.census("edilizia-ance-impiegati"),
    pytest.mark.census("edilizia-artigianato-cna"),
]

_IMPIEGATI, _OPERAI = "edilizia-ance-impiegati", "edilizia-ance"
_ARTISANS = "edilizia-artigianato-cna"
_OCTOBER, _HIRED = date(2025, 10, 1), date(2026, 10, 1)
_CODE = "IMPORTO_SOSTITUTIVO_PREVEDI"


def _run(
    run: PayrollRun,
    hired: date | None = None,
    ended: date | None = None,
    *,
    slug: str = _IMPIEGATI,
    level: str = "3",
    before: bool | None = False,
    hours: str | None = None,
    earlier: tuple[str, ...] | None = None,
    apprentice: bool = False,
    part_time: bool = False,
) -> PeriodResult:
    hired = hired or (_HIRED if run.month >= 10 else _OCTOBER)
    operaio = hours is not None or slug == _OPERAI
    full, half = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 20),
            employment=Employment(
                ccnl_id=slug,
                level_code=level,
                category=WorkerCategory.OPERAIO
                if operaio
                else WorkerCategory.QUADRO
                if level == "7Q"
                else WorkerCategory.IMPIEGATO,
                contract_type=Apprentice(months_elapsed=1, track="standard")
                if apprentice
                else Permanent(),
                employment_period=EmploymentPeriod(hired, ended),
                weekly_hours=half if part_time else full,
                full_time_weekly_hours=full,
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                paid_into_fund_before=before,
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                ordinary_hours_worked=None
                if hours is None
                else ContributableHours(Decimal(hours)),
                earlier_ordinary_hours=None
                if earlier is None
                else tuple(Decimal(h) for h in earlier),
            ),
            opening_state=fresh_tax_year(),
        )
    )


def _account(result: PeriodResult, account: str) -> Decimal:
    entries = result.ledger_entries
    return sum((e.amount for e in entries if e.account == account), Decimal(0))


def _contribution(result: PeriodResult) -> Decimal:
    return _account(result, "pension_fund_employer")


def _sum(result: PeriodResult) -> Decimal | None:
    paid = (
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == _CODE
    )
    return next(paid, None)


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


_REGULAR = PayrollRun.regular


@pytest.mark.parametrize(
    ("run", "hired", "owed"),
    [
        (_REGULAR(2026, 10), _HIRED, "0"),
        (_REGULAR(2026, 12), _HIRED, "0"),
        (PayrollRun.thirteenth(2026, 12), _HIRED, "0"),
        (_REGULAR(2026, 1), _OCTOBER, "55.25"),
        (_REGULAR(2026, 2), _OCTOBER, "13.00"),
        (_REGULAR(2026, 1), date(2025, 10, 20), "0"),
        (_REGULAR(2026, 2), date(2025, 10, 20), "54.17"),
        (_REGULAR(2026, 1), date(2025, 10, 17), "54.17"),
        (_REGULAR(2026, 1), date(2025, 9, 30), "13.00"),
        (_REGULAR(2026, 6), date(2026, 3, 1), "52.00"),
        (_REGULAR(2026, 7), date(2026, 4, 1), "55.25"),
    ],
    ids=[
        "first-month",
        "third-month",
        "tredicesima-of-the-third",
        "fourth-month",
        "fifth-month",
        "twelve-days-do-not-count",
        "fourth-counted-month",
        "fifteen-days-count",
        "hired-the-day-before",
        "premio-annuo-of-the-same-month",
        "premio-annuo-of-the-third",
    ],
)
def test_the_contribution_starts_from_the_fourth_month(
    run: PayrollRun, hired: date, owed: str
) -> None:
    """Points 1 and 2: none for three months, the fourth pays four."""
    assert _contribution(_run(run, hired)) == Decimal(owed)


def test_who_paid_before_starts_from_the_first_month() -> None:
    """Point 4: 13.00 in October and no sum at the end."""
    result = _run(_REGULAR(2026, 10), before=True)
    assert _contribution(result) == Decimal("13.00")
    closing = _run(_REGULAR(2026, 11), ended=date(2026, 11, 30), before=True)
    assert _sum(closing) is None


def test_an_unknown_earlier_payment_gives_a_notice() -> None:
    """Computed as if none was paid, with a notice up to the fourth month."""
    code = "fund_contributions_before_unknown"
    first = _run(_REGULAR(2026, 10), before=None)
    assert _contribution(first) == 0
    assert [i.blocks for i in first.issues if i.code == code] == [False]
    assert code in _codes(_run(_REGULAR(2026, 1), before=None))
    assert code not in _codes(_run(_REGULAR(2026, 2), before=None))
    assert code not in _codes(_run(_REGULAR(2026, 10)))


def test_a_part_time_pays_the_four_months_in_proportion() -> None:
    """Half time: 6.50 x 4 and half of the ratei, 1.63: 27.63."""
    result = _run(_REGULAR(2026, 1), part_time=True)
    assert _contribution(result) == Decimal("27.63")


@pytest.mark.parametrize(
    ("ended", "paid", "contribution"),
    [
        (date(2026, 1, 31), "31.20", "0"),
        (date(2026, 2, 14), "31.20", "0"),
        (date(2026, 2, 15), None, "58.50"),
    ],
    ids=["three-months", "fourteen-days-more", "fifteen-days-more"],
)
def test_the_sum_at_the_end_of_three_months(
    ended: date, paid: str | None, contribution: str
) -> None:
    """Point 3 and the addendum: table A for each month, or the contribution."""
    result = _run(_REGULAR(2026, ended.month), date(2025, 11, 1), ended)
    assert _sum(result) == (None if paid is None else Decimal(paid))
    assert _contribution(result) == Decimal(contribution)


def test_the_sum_is_taxed_and_out_of_the_tfr() -> None:
    """31.20 more gross and no quota on it.

    The quota pays the 0.50% of L. 297/1982 on the INPS base, 0.16 more.
    """
    end = date(2026, 1, 31)
    paid = _run(_REGULAR(2026, 1), date(2025, 11, 1), end)
    other = _run(_REGULAR(2026, 1), date(2025, 11, 1), end, before=True)
    assert paid.period_gross - other.period_gross == Decimal("31.20")
    lost = _account(other, "tfr_accrual") - _account(paid, "tfr_accrual")
    assert lost == Decimal("0.16")
    kept = "employee_contributions"
    assert _account(paid, kept) - _account(other, kept) == Decimal("2.95")


def test_the_operai_pay_the_first_months_on_their_hours() -> None:
    """13 for each of four months of 160 hours; without the hours a blocker."""
    january = _run(
        _REGULAR(2026, 1),
        slug=_OPERAI,
        level="2",
        hours="160",
        earlier=("160", "160", "160"),
    )
    assert _contribution(january) == Decimal(52)
    unknown = _run(_REGULAR(2026, 1), slug=_OPERAI, level="2", hours="160")
    assert "contractual_fund_earlier_hours_unknown" in _codes(unknown)
    assert not unknown.is_payable


def test_the_sum_of_the_operai_goes_to_the_cassa_net() -> None:
    """0.060876 x 480 = 29.22, 29 gross; its net leaves the pay for the Cassa.

    Contributions at 9.49%, 2.75, and the IRPEF of the run in proportion.
    """
    result = _run(
        _REGULAR(2026, 12),
        ended=date(2026, 12, 31),
        slug=_OPERAI,
        level="2",
        hours="160",
        earlier=("160", "160"),
    )
    assert _sum(result) == Decimal(29)
    (accrual,) = [
        i
        for i in result.pay_items
        if i.item_id.startswith("fund_end_sum_") and i.item_id.endswith("_accrual")
    ]
    (decision,) = [
        d for d in result.decisions if d.reason_code == "contractual_fund_end_sum_paid"
    ]
    kept = sum(
        Decimal(str(decision.inputs[k])) for k in ("employee_contributions", "irpef")
    )
    assert decision.inputs["employee_contributions"] == Decimal("2.75")
    assert accrual.amount == 29 - kept


@pytest.mark.parametrize(
    ("hours", "earlier", "code"),
    [
        ("160", None, "contractual_fund_earlier_hours_unknown"),
        (None, ("160",), "contractual_fund_end_hours_unknown"),
    ],
    ids=["earlier-hours", "hours-of-the-month"],
)
def test_the_sum_of_the_operai_needs_the_hours(
    hours: str | None, earlier: tuple[str, ...] | None, code: str
) -> None:
    """The hours not stated leave the sum out with a blocker."""
    result = _run(
        _REGULAR(2026, 11),
        ended=date(2026, 11, 30),
        slug=_OPERAI,
        level="2",
        hours=hours,
        earlier=earlier,
    )
    assert _sum(result) is None
    assert code in _codes(result)


def test_a_job_within_a_month_has_no_earlier_hours() -> None:
    """Hired and ended in October, 80 hours: 0.060876 x 80 = 4.87, 5."""
    result = _run(
        _REGULAR(2026, 10),
        ended=date(2026, 10, 10),
        slug=_OPERAI,
        level="2",
        hours="80",
    )
    assert _sum(result) == Decimal(5)


def test_a_sum_under_half_a_euro_is_not_paid() -> None:
    """One day of eight hours: 0.060876 x 8 = 0.49, rounded to the euro 0."""
    result = _run(
        _REGULAR(2026, 10),
        ended=date(2026, 10, 1),
        slug=_OPERAI,
        level="2",
        hours="8",
    )
    assert _sum(result) is None
    assert not {c for c in _codes(result) if c.startswith("contractual_fund_")}


def test_the_tables_print_no_apprentice() -> None:
    """The sum of an apprentice is left out with an issue."""
    result = _run(_REGULAR(2026, 11), ended=date(2026, 11, 30), apprentice=True)
    assert _sum(result) is None
    assert "contractual_fund_end_sum_not_computed" in _codes(result)


_MONTH = (_REGULAR(2026, 10), _HIRED, date(2026, 10, 31))


@pytest.mark.parametrize(
    ("slug", "level", "value"),
    [
        (_IMPIEGATI, "1", "8.00"),
        (_IMPIEGATI, "2", "9.36"),
        (_IMPIEGATI, "3", "10.40"),
        (_IMPIEGATI, "4", "11.20"),
        (_IMPIEGATI, "5", "12.00"),
        (_IMPIEGATI, "6", "14.40"),
        (_IMPIEGATI, "7", "16.00"),
        (_ARTISANS, "1", "8.00"),
        (_ARTISANS, "2", "9.20"),
        (_ARTISANS, "3", "10.40"),
        (_ARTISANS, "4", "11.12"),
        (_ARTISANS, "5", "12.00"),
        (_ARTISANS, "6", "14.40"),
        (_ARTISANS, "7", "16.40"),
        (_ARTISANS, "7Q", "16.40"),
    ],
    ids=str,
)
def test_table_a(slug: str, level: str, value: str) -> None:
    """One month of an impiegato: the value of his level."""
    assert _sum(_run(*_MONTH, slug=slug, level=level)) == Decimal(value)


@pytest.mark.parametrize(
    ("slug", "level", "value"),
    [
        (_OPERAI, "1", "52"),
        (_OPERAI, "2", "61"),
        (_OPERAI, "3", "68"),
        (_OPERAI, "4", "73"),
        (_ARTISANS, "1", "52"),
        (_ARTISANS, "2", "60"),
        (_ARTISANS, "3", "68"),
        (_ARTISANS, "4", "72"),
        (_ARTISANS, "5", "78"),
    ],
    ids=str,
)
def test_table_b(slug: str, level: str, value: str) -> None:
    """A thousand hours in all: 0.052060, 0.060876, ... to the euro."""
    result = _run(
        _REGULAR(2026, 11),
        ended=date(2026, 11, 30),
        slug=slug,
        level=level,
        hours="160",
        earlier=("840",),
    )
    assert _sum(result) == Decimal(value)
