"""Commercio: three clauses on the end of the employment and on a long illness.

2026 text (PDF pages).

Allegato 6, art. 108 of 1994 (pp. 294-295), conventional seniority "agli effetti
del preavviso o della relativa indennità sostitutiva": "mutilati ed invalidi di
guerra: un anno", "cumulabili fino al limite di trentasei mesi".  Level 4, in
service from 1 January 2023, one increment of 20.66: 1,257.46 + 524.22 + 20.66 =
1,802.34, with the ratei of the 13th and 14th 2,102.73.  Dismissed on 31 March
2026 after 38 months: 20 days, 2,102.73 x 20 / 30 = 1,401.82.  With 24 months
more, 62: 30 days, 2,102.73.  Hired on 1 January 2024, 26 months and no
increment, 1,781.68 x 14 / 12 = 2,078.63: 60 months stated count 36, 62 in all,
2,078.63; 33 do not reach the five years, 1,385.75.  A resignation keeps its days.

Art. 255 (pp. 247-248): the TFR "non oltre 45 giorni", then "un interesse del 2%
superiore al tasso ufficiale di sconto".  End 31 March 2026, term 15 May, paid on
14 June: 30 days.  4,500 at 2% + 2%: 4,500 x 0.04 x 30 / 365 = 14.79, taxed apart
at the 23% of the TFR, 3.40.

Protocol of the operatori di vendita, art. 17 (p. 504): the ratei in the sickness
"limitatamente al periodo di obbligatoria conservazione del posto", art. 12 (p.
498) eight months up to six years of service, twelve over.  Ill for the whole of
2026: the 13th is 8/12 with four years of service, whole with eight; 12 months
before June 2026 are whole.
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    SicknessEpisode,
    TerminationTFREvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.run.models import RunKind
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("commercio-confcommercio")

_END = date(2026, 3, 31)
_ACT = date(2026, 3, 1)
_COMMERCIO = "commercio-confcommercio"
_NO_SALES = CommissionFacts(twelve_month_average=Decimal(0))


def _employment(
    period: EmploymentPeriod, level: str = "4", ccnl_id: str = _COMMERCIO
) -> Employment:
    return Employment(
        ccnl_id=ccnl_id,
        level_code=level,
        contract_type=Permanent(),
        seniority=SeniorityFact.since(
            period.started_on, SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        employment_period=period,
    )


def notice(
    hired: date,
    months: int | None,
    *,
    resigned: bool = False,
    employment: tuple[str, str] = (_COMMERCIO, "4"),
) -> Decimal:
    """Return the notice indemnity of an end on 31 March 2026.

    ``employment`` is the CCNL and the level.

    Returns:
        What the employer owes, or the worker who resigns.
    """
    ccnl_id, level = employment
    cause = TerminationCause.RESIGNATION if resigned else TerminationCause.DISMISSAL
    act = NoticeIndemnityEvent(
        _END,
        withheld_from_worker=True if resigned else None,
        conventional_seniority_months=months,
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=_employment(
                EmploymentPeriod(hired, _END, ended_by=cause, just_cause=False),
                level,
                ccnl_id,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(act,)),
        )
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "termination_notice" and "unworked_days" in d.inputs
    )
    assert decision.amount is not None
    return decision.amount


@pytest.mark.parametrize(
    ("hired", "months", "paid"),
    [
        (date(2023, 1, 1), None, "1401.82"),
        (date(2023, 1, 1), 0, "1401.82"),
        (date(2023, 1, 1), 24, "2102.73"),
        (date(2024, 1, 1), 33, "1385.75"),
        (date(2024, 1, 1), 60, "2078.63"),
    ],
    ids=["none", "zero", "two-titles", "short-of-five-years", "limit-of-36"],
)
def test_the_conventional_seniority(hired: date, months: int | None, paid: str) -> None:
    """The months stated lengthen the notice of a dismissal, at most 36."""
    assert notice(hired, months) == Decimal(paid)


def test_the_conventional_seniority_leaves_a_resignation_as_it_is() -> None:
    """The worker owes the notice of the service alone."""
    hired = date(2023, 1, 1)
    owed = notice(hired, None, resigned=True)
    assert owed
    assert notice(hired, 24, resigned=True) == owed


def settled(
    paid_on: date,
    official_rate: str | None,
    ccnl_id: str = "commercio-confcommercio",
    level: str = "4",
) -> PeriodResult:
    """Return the run that pays 4,500 of TFR on ``paid_on``.

    Returns:
        A termination run of March 2026.
    """
    employment = Employment(
        ccnl_id=ccnl_id,
        level_code=level,
        contract_type=Permanent(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        employment_period=EmploymentPeriod(date(2020, 1, 1), _END),
    )
    event = TerminationTFREvent(
        _END,
        amount=Decimal(4500),
        separate_tax_rate=Decimal("0.23"),
        official_rate=None if official_rate is None else Decimal(official_rate),
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun(run_kind=RunKind.TERMINATION, month=3, year=2026),
            payment_date=paid_on,
            employment=employment,
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )


def interest(result: PeriodResult, account: AccountKind) -> Decimal:
    """Return the interest posted on ``account``.

    Returns:
        The sum of its entries, zero without any.
    """
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.entry_id.startswith("tfr_interest") and e.account is account
        ),
        Decimal(0),
    )


def test_the_interest_of_a_tfr_paid_late() -> None:
    """14.79 for 30 days, 3.40 of separate tax, in the net."""
    late, unstated = (settled(date(2026, 6, 14), rate) for rate in ("0.02", None))

    assert interest(late, AccountKind.TFR_SETTLEMENT) == Decimal("14.79")
    assert interest(late, AccountKind.SEPARATE_TAX) == Decimal("3.40")
    assert late.period_net - unstated.period_net == Decimal("11.39")


@pytest.mark.parametrize(
    ("paid_on", "notices"),
    [(date(2026, 5, 15), 0), (date(2026, 5, 16), 1)],
    ids=["last-day", "day-after"],
)
def test_a_late_tfr_without_the_rate_has_a_notice(paid_on: date, notices: int) -> None:
    """From the 46th day, and the run is not blocked by it."""
    result = settled(paid_on, None)
    late = [i for i in result.issues if i.code == "tfr_late_interest_rate_unstated"]

    assert len(late) == notices
    assert not any(i.blocks for i in late)
    assert interest(result, AccountKind.TFR_SETTLEMENT) == 0


def extra_month(
    hired: date,
    kind: str,
    events: tuple[WorkEvent, ...] | None = None,
    ccnl_id: str = _COMMERCIO,
) -> Decimal:
    """Return the base pay of an extra month of 2026 of level OV1.

    Returns:
        The paga base in the 13th or the 14th, ill since 1 January without
        ``events``.
    """

    def illness(month: int) -> tuple[WorkEvent, ...]:
        last = date(2026, month, monthrange(2026, month)[1])
        return (SicknessEpisode("S", date(2026, 1, 1), last),)

    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=_employment(EmploymentPeriod(hired), "OV1", ccnl_id),
            employer=EMPLOYER,
            current_year=employment_only(),
            default_facts=PeriodFacts(commission=_NO_SALES),
            periods={
                month: PeriodFacts(
                    events=events or illness(month), commission=_NO_SALES
                )
                for month in range(1, 13)
            },
        )
    )
    (amount,) = [
        i.amount
        for r in year.period_results
        if r.run is not None and str(r.run.run_id).endswith(kind)
        for i in r.pay_items
        if i.item_id.startswith("base_salary_")
    ]
    return amount


@pytest.mark.parametrize(
    ("hired", "kind", "paid"),
    [
        (date(2022, 1, 1), "thirteenth", "8"),
        (date(2022, 1, 1), "fourteenth", "12"),
        (date(2018, 1, 1), "thirteenth", "12"),
    ],
    ids=["eight-months", "before-june", "twelve-months"],
)
def test_the_ratei_stop_with_the_comporto(hired: date, kind: str, paid: str) -> None:
    """Twelfths of the paga base of OV1, 1,187.00 in June, 1,220.04 in December."""
    base = "1187.00" if kind == "fourteenth" else "1220.04"
    assert extra_month(hired, kind) == (Decimal(base) * Decimal(paid) / 12).quantize(
        Decimal("0.01")
    )


def test_a_work_injury_keeps_its_ratei() -> None:
    """Art. 12 (p. 499): the post is kept until the INAIL indemnity ends."""
    injury = (WorkInjuryEvent(date(2026, 1, 1), date(2026, 12, 31)),)
    assert extra_month(date(2022, 1, 1), "thirteenth", injury) == Decimal("1220.04")
