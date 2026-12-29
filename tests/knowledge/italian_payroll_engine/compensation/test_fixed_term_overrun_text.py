"""A fixed term that goes on past its term, D.Lgs. 81/2015 art. 22.

Normattiva, text in force from 1 March 2017 (page sha256 02d9e43cc269): "una
maggiorazione della retribuzione per ogni giorno di continuazione del rapporto
pari al 20 per cento fino al decimo giorno successivo e al 40 per cento per
ciascun giorno ulteriore"; past the thirtieth day of a contract shorter than
six months, the fiftieth of the others, the contract is permanent.

Logistica art. 55 c. 11 (p. 68, PDF 99d743d09249) stops the 40% at the
twentieth day: the law gives it "per ciascun giorno ulteriore" and stands.

Term on 30 April 2026.  May has 31 days past it: 10 x 0.20 + 21 x 0.40 = 10.4
days of pay, each a thirtieth of the month.  Read on the working days alone
at a twenty-sixth (8 x 0.20 + 18 x 0.40 = 8.8) the level 3 of the Logistica
would be owed 662.21 instead of 678.27; with the stop of the clause, 417.40.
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
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_YEAR = date(2025, 5, 1)
_JANUARY = date(2026, 1, 1)
_TERM = date(2026, 4, 30)


def _run(
    ccnl_id: str,
    level: str,
    category: WorkerCategory,
    month: int = 5,
    *,
    hired: date = _YEAR,
    ended: date | None = None,
    exclusion: NaspiExclusion = NaspiExclusion.NONE,
    events: tuple[AbsenceEvent, ...] = (),
    options: dict[str, str] | None = None,
    fourteenth: bool = False,
    hours: tuple[int, int, int] | None = None,
) -> PeriodResult:
    """Run a month of a fixed term ended on 30 April 2026.

    ``hours`` are those of domestic work: of the week, of a full week and
    those of the month that owe the INPS.

    Returns:
        The result of the run.
    """
    week, full, month_hours = hours or (None, None, None)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=(
                PayrollRun.fourteenth(2026, month)
                if fourteenth
                else PayrollRun.regular(2026, month)
            ),
            payment_date=date(2026, month, 28),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                roles=frozenset(),
                contract_type=FixedTerm(
                    renewals=0,
                    naspi_exclusion=exclusion,
                    term_ends_on=_TERM,
                ),
                employment_period=EmploymentPeriod(hired, ended),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=None if week is None else WeeklyHours(Decimal(week)),
                full_time_weekly_hours=(
                    None if full is None else WeeklyHours(Decimal(full))
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(20), options=options or {}),
            facts=PeriodFacts(
                events=events,
                contributable_hours=(
                    None
                    if month_hours is None
                    else ContributableHours(Decimal(month_hours))
                ),
            ),
        )
    )


def _staff(
    month: int = 5, *, hired: date = _YEAR, ended: date | None = None
) -> PeriodResult:
    return _run(
        "logistica-trasporto-confetra",
        "3",
        WorkerCategory.IMPIEGATO,
        month,
        hired=hired,
        ended=ended,
    )


def _surcharge(result: PeriodResult) -> Decimal | None:
    return next(
        (i.amount for i in result.pay_items if "overrun" in i.item_id),
        None,
    )


def _notices(result: PeriodResult) -> list[str]:
    return [i.code for i in result.issues if i.code.startswith("fixed_term_")]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_days_of_the_staff() -> None:
    """1,956.54 / 30 x 10.4 = 678.27; to 10 May alone, x 2 = 130.44."""
    assert _surcharge(_staff(4)) is None
    assert _surcharge(_staff()) == Decimal("678.27")
    assert _surcharge(_staff(ended=date(2026, 5, 10))) == Decimal("130.44")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_contract_becomes_permanent() -> None:
    """After 50 days 19 days of June, x 7.6 = 495.66; after 30, x 10 = 652.18."""
    june, july = _staff(6), _staff(7)
    short = _staff(hired=_JANUARY)

    assert _surcharge(june) == Decimal("495.66")
    assert _surcharge(july) is None
    assert _surcharge(short) == Decimal("652.18")
    assert _notices(_staff(4)) == []
    assert _notices(_staff()) == ["fixed_term_past_its_term"]
    assert _notices(june) == _notices(july) == ["fixed_term_converted"]
    assert _notices(short) == ["fixed_term_converted"]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_surcharge_is_pay() -> None:
    """In the INPS and TFR bases: 2,634.81 of gross, TFR on the whole."""
    result = _staff()
    base = result.contribution_breakdown.components[0].base

    assert result.period_gross == Decimal("2634.81")
    assert base == Decimal(2635)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_days_of_a_driver() -> None:
    """Level B3: 2,020.37 / 30 x 10.4 = 700.39."""
    result = _run(
        "logistica-trasporto-confetra-viaggiante", "B3", WorkerCategory.OPERAIO
    )

    assert _surcharge(result) == Decimal("700.39")


@pytest.mark.parametrize(
    ("ccnl_id", "level", "category", "amount"),
    [
        ("turismo-federalberghi", "4", WorkerCategory.OPERAIO, "587.84"),
        ("autoscuole-unasca", "4", WorkerCategory.IMPIEGATO, "523.40"),
        ("aziende-termali-federterme", "4", WorkerCategory.OPERAIO, "548.21"),
        ("pubblici-esercizi-fipe-angem", "4", WorkerCategory.OPERAIO, "572.93"),
        ("metalmeccanico-federmeccanica", "C3", WorkerCategory.OPERAIO, "748.20"),
        ("commercio-confcommercio", "4", WorkerCategory.IMPIEGATO, "617.65"),
    ],
)
def test_the_law_is_for_every_ccnl(
    ccnl_id: str, level: str, category: WorkerCategory, amount: str
) -> None:
    """The pay of the month over 30, times 10.4."""
    result = _run(ccnl_id, level, category)

    assert _surcharge(result) == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "hours", "amount"),
    [
        ("lavoro-domestico-convivente", (54, 54, 234), "434.44"),
        ("lavoro-domestico-convivente-orario-ridotto", (30, 54, 130), "324.89"),
        ("lavoro-domestico-non-convivente", (25, 40, 108), "279.79"),
    ],
)
def test_domestic_work(ccnl_id: str, hours: tuple[int, int, int], amount: str) -> None:
    """Level BS: 1,253.19, 937.18 and 807.08 over 30, times 10.4.

    The pay of a worker who lives in holds the board and lodging: 1,053.39
    and 737.39 in money, 199.80 the indemnity of the month.
    """
    result = _run(ccnl_id, "BS", WorkerCategory.OPERAIO, hours=hours)

    assert _surcharge(result) == Decimal(amount)


def test_seasonal_work_takes_the_surcharge() -> None:
    """Art. 29 does not leave it out: 587.84 at the Alberghi, as the others."""
    result = _run(
        "turismo-federalberghi",
        "4",
        WorkerCategory.OPERAIO,
        exclusion=NaspiExclusion.SEASONAL,
    )

    assert _surcharge(result) == Decimal("587.84")


def test_a_special_service_past_its_three_days() -> None:
    """Hired on 29 April to the 30th: nothing to 1 May, a surcharge to the 5th.

    The five days of May are five fifths of a day: 1,695.69 / 30 = 56.52.
    """

    def surcharge(ended: date) -> tuple[Decimal | None, list[str]]:
        result = _run(
            "turismo-federalberghi",
            "4",
            WorkerCategory.OPERAIO,
            hired=date(2026, 4, 29),
            ended=ended,
            exclusion=NaspiExclusion.SHORT_SERVICE,
        )
        return _surcharge(result), _notices(result)

    assert surcharge(date(2026, 5, 1)) == (None, [])
    assert surcharge(date(2026, 5, 5)) == (
        Decimal("56.52"),
        ["fixed_term_past_its_term"],
    )


def test_an_unpaid_day_adds_nothing() -> None:
    """Level 4 of the Alberghi, 11 to 13 May without pay: 1,695.69 / 30 x 9.2."""

    def surcharge(*, no_pay_due: bool) -> Decimal | None:
        days = AbsenceEvent(
            date(2026, 5, 11),
            Decimal(20),
            end_date=date(2026, 5, 13),
            working_days=3,
            suspends_accrual=False,
            no_pay_due=no_pay_due,
        )
        return _surcharge(
            _run("turismo-federalberghi", "4", WorkerCategory.OPERAIO, events=(days,))
        )

    assert surcharge(no_pay_due=True) == Decimal("520.01")
    assert surcharge(no_pay_due=False) == Decimal("587.84")


def test_the_rest_of_a_seasonal_worker_is_no_overrun() -> None:
    """Pubblici esercizi art. 127: the term is "automaticamente prorogato"."""

    def surcharge(options: dict[str, str]) -> Decimal | None:
        return _surcharge(
            _run(
                "pubblici-esercizi-fipe-angem",
                "4",
                WorkerCategory.OPERAIO,
                exclusion=NaspiExclusion.SEASONAL,
                options=options,
            )
        )

    assert surcharge({"seasonal_business": "seasonal"}) is None
    assert surcharge({}) == Decimal("572.93")


def test_an_extra_month_adds_nothing() -> None:
    """The fourteenth of June adds nothing: the regular run of the month does."""
    result = _run(
        "turismo-federalberghi", "4", WorkerCategory.OPERAIO, 6, fourteenth=True
    )

    assert _surcharge(result) is None
