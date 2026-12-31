"""Cooperative agriculture: daily quotas and Art. 62 nursery-worker sickness."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PeriodResult
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "cooperative-consorzi-agricoli"
_FIRST = date(2026, 3, 9)
pytestmark = pytest.mark.census("cooperative-consorzi-agricoli")


def test_quotas_still_require_daily_deduction_review() -> None:
    """Arts. 48 and 60: one hour of EUR 1,719.73 / 169 rounds to EUR 10.18."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.absence_rules is not None
    assert work.absence_rules.daily_divisor_method == "by_26"
    assert work.absence_rules.provenance is not None
    assert work.absence_rules.provenance.status == "derived"
    hourly = regular_period(
        ccnl_id=_AGREEMENT, month=3, events=(AbsenceEvent(_FIRST, Decimal(1)),)
    )
    assert hourly.unpaid_absence_deduction == Decimal("10.18")
    with pytest.raises(MissingRuleError, match="status derived"):
        regular_period(
            ccnl_id=_AGREEMENT,
            month=3,
            events=(AbsenceEvent(_FIRST, Decimal("6.5"), working_days=1),),
        )


def test_nursery_annual_cap_and_ordinary_retention() -> None:
    """Art. 62: 90 paid days per year, 180 protected days in 12 months."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    rules = work.sickness_rules_by_role["florovivaista"]
    assert rules.daily_share_annual_max_days == 90
    (window,) = rules.comporto_windows
    assert (window.comporto_days, window.window_months) == (180, 12)


def _nursery_sickness(last: int, *, recognized: bool) -> PeriodResult:
    """Run one explicitly identified nursery worker with a stated February wage.

    Returns:
        The March payroll result.
    """
    return regular_period(
        month=3,
        employment=Employment(
            ccnl_id=_AGREEMENT,
            level_code="4",
            seniority=new_hire(2026),
            category=WorkerCategory.OPERAIO,
            roles=frozenset({"florovivaista"}),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
        ),
        events=(
            SicknessEpisode(
                "nursery",
                _FIRST,
                date(2026, 3, last),
                inps_recognized=recognized,
                contractual_daily_wage_by_year={2026: Decimal(80)},
            ),
        ),
    )


@pytest.mark.parametrize(
    ("last", "recognized", "expected"),
    [(11, True, 0), (12, False, 0), (12, True, 80)],
)
def test_recognized_sickness_reaches_back_to_day_one(
    last: int, recognized: bool, expected: int
) -> None:
    """Art. 62: four days x 25% x EUR 80 = EUR 80; three days or refusal = zero."""
    result = _nursery_sickness(last, recognized=recognized)
    supplement = sum(
        item.amount
        for item in result.pay_items
        if item.item_id.endswith(("_crnz", "_intg"))
    )
    assert supplement == Decimal(expected)


@pytest.mark.parametrize(
    ("last", "member", "indemnity", "top_up"),
    [
        (13, False, "47.49", "32.51"),
        (23, False, "522.36", "217.64"),
        (13, True, "47.49", "0"),
    ],
    ids=["day-4", "day-15", "cassa"],
)
def test_art_63_permanent_agricultural_injury(
    last: int, member: bool, indemnity: str, top_up: str
) -> None:
    """EUR 100 February wage: EUR 80 on day 4; EUR 100 from day 15.

    Day 4: 80 less 47.49 = 32.51 (was zero). Through day 15: eight
    payable 80 quotas and one 100 quota, less 522.36 INAIL = 217.64.
    A declared fund member's top-up does not enter payroll.
    """
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id=_AGREEMENT,
            level_code="4",
            seniority=new_hire(2026),
            category=WorkerCategory.OPERAIO,
            roles=frozenset({"operaio_agricolo"}),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
        ),
        employer=replace(EMPLOYER, extra_legem_fund_member=member),
        events=(
            WorkInjuryEvent(
                _FIRST,
                date(2026, 3, last),
                contractual_wage_by_year={2026: Decimal(100)},
            ),
        ),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal("119.06")  # 3 x 60% x 1,719.73/26.
    assert decision.inputs["indemnity"] == Decimal(indemnity)
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["integration"] == Decimal(top_up)


def test_art_50_enpaia_advance() -> None:
    """The certified EUR 126 net basis pays 80%, then 100%, as ENPAIA."""
    worker = Employment(
        ccnl_id=_AGREEMENT,
        level_code="4",
        seniority=new_hire(2026),
        category=WorkerCategory.IMPIEGATO,
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    for first, last, expected in (
        (_FIRST, date(2026, 3, 12), "100.80"),
        (date(2026, 1, 1), date(2026, 4, 1), "126.00"),
    ):
        result = regular_period(
            month=last.month,
            employment=worker,
            events=(WorkInjuryEvent(first, last, insurer_net_daily_pay=Decimal(126)),),
        )
        (advance,) = [
            item for item in result.pay_items if item.item_id.endswith("_enpaia")
        ]
        assert advance.amount == Decimal(expected)
        assert not any(item.item_id.endswith("_inail") for item in result.pay_items)


def _manual_injury(
    role: str, event: WorkInjuryEvent, *, fixed: bool, member: bool | None
) -> tuple[CalculationDecision, PeriodResult]:
    """Run March or July payroll for a specified manual role.

    Returns:
        The injury decision and the complete payroll result.
    """
    result = regular_period(
        month=event.ended_on.month,
        employment=Employment(
            ccnl_id=_AGREEMENT,
            level_code="4",
            seniority=new_hire(2025),
            category=WorkerCategory.OPERAIO,
            roles=frozenset({role}),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=FixedTerm() if fixed else Permanent(),
            employment_period=EmploymentPeriod(
                date(2025, 1, 1), date(2026, 12, 31) if fixed else None
            ),
            pension_fund=NoPensionFund(),
        ),
        employer=replace(EMPLOYER, extra_legem_fund_member=member),
        events=(event,),
    )
    (decision,) = [
        row for row in result.decisions if row.capability == "workplace_injury"
    ]
    return decision, result


@pytest.mark.parametrize(
    ("fixed", "offset", "worked", "paid"),
    [
        pytest.param(True, 48, 30, True, id="fixed-last"),
        pytest.param(True, 49, 30, False, id="fixed-expired"),
        pytest.param(True, 48, 29, False, id="fixed-short-streak"),
        pytest.param(True, 48, None, False, id="fixed-unknown-streak"),
        pytest.param(False, 183, None, True, id="permanent-last"),
        pytest.param(False, 184, None, False, id="permanent-expired"),
    ],
)
def test_art_62_nursery_injury(
    fixed: bool, offset: int, worked: int | None, paid: bool
) -> None:
    """The last eligible July day tops up to EUR 100, less statutory pay."""
    last = date(2026, 7, 1)
    event = WorkInjuryEvent(
        last - timedelta(days=offset),
        last,
        contractual_wage_by_year={2026: Decimal(100)},
        top_up_days_in_year=0,
        continuous_work_days_before=worked,
    )
    decision, result = _manual_injury("florovivaista", event, fixed=fixed, member=False)
    top_up = decision.inputs["integration"]
    assert decision.inputs["indemnity"] == Decimal("53.91" if fixed else "60.27")
    assert top_up == (Decimal("46.09" if fixed else "39.73") if paid else 0)
    assert any(
        issue.code == "injury_work_streak_unknown" for issue in result.issues
    ) == (fixed and worked is None)


@pytest.mark.parametrize(
    ("member", "wage", "paid", "missing"),
    [
        pytest.param(False, True, True, None, id="employer"),
        pytest.param(True, True, False, None, id="fund"),
        pytest.param(
            False, False, False, "contractual_wage_by_year", id="wage-unknown"
        ),
        pytest.param(None, True, False, "extra_legem_fund_member", id="fund-unknown"),
    ],
)
def test_art_63_fixed_agricultural_injury(
    member: bool | None, wage: bool, paid: bool, missing: str | None
) -> None:
    """Keep the difference to 80% of the EUR 100 conventional comparator."""
    event = WorkInjuryEvent(
        _FIRST,
        date(2026, 3, 13),
        contractual_wage_by_year={2026: Decimal(100)} if wage else None,
    )
    decision, result = _manual_injury(
        "operaio_agricolo", event, fixed=True, member=member
    )
    indemnity = decision.inputs["indemnity"]
    assert isinstance(indemnity, Decimal)
    assert decision.inputs["integration"] == (80 - indemnity if paid else 0)
    assert [
        issue.fact
        for issue in result.issues
        if issue.code == "injury_reference_wage_unknown"
    ] == ([missing] if missing else [])


@pytest.mark.parametrize(
    ("temporary", "member", "waiting", "top_up"),
    [
        pytest.param(False, False, "240.00", "46.93", id="permanent-direct"),
        pytest.param(True, False, "240.00", "30.00", id="temporary-direct"),
        pytest.param(False, True, "0.00", "0.00", id="fund"),
    ],
)
def test_art_63_agricultural_sickness(
    temporary: bool, member: bool, waiting: str, top_up: str
) -> None:
    """Arts. 12(c), 63: EUR 80 target on a declared EUR 100 daily wage.

    Three waiting days x EUR 80. Day 4 permanent: EUR 80 less EUR 33.07
    statutory (50% of 1719.73/26). Temporary: EUR 80 less EUR 50 direct
    statutory (50% of the declared conventional wage). Fund pays outside payroll.
    """
    result = commercio_run(
        SicknessEpisode(
            "s",
            _FIRST,
            date(2026, 3, 12),
            prior_worked_days=120,
            contractual_daily_wage_by_year={2026: Decimal(100)},
        ),
        ccnl_id=_AGREEMENT,
        level_code="4",
        month=3,
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"operaio_agricolo"}),
        contract_type=FixedTerm(planned_months=12) if temporary else Permanent(),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        employer=replace(EMPLOYER, extra_legem_fund_member=member),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["carenza_pay"] == Decimal(waiting)
    assert decision.inputs["employer_integration"] == Decimal(top_up)


@pytest.mark.parametrize(
    ("hire", "month", "day", "expected"),
    [
        pytest.param(date(2025, 1, 1), 4, 2, "99.22", id="three-months"),
        pytest.param(date(2019, 1, 1), 6, 2, "105.02", id="five-months"),
        pytest.param(date(2014, 1, 1), 7, 3, "182.19", id="six-months"),
    ],
)
def test_art_50_clerical_bands(hire: date, month: int, day: int, expected: str) -> None:
    """Art. 50 p. 99: /26 x 1.5 of 1719.73 or 1746.02 + 74.37.

    The last case has two full days then half: (1746.02 + 148.74)/26 x 2.5.
    """
    result = commercio_run(
        SicknessEpisode("s", date(2026, 1, 1), date(2026, month, day)),
        ccnl_id=_AGREEMENT,
        level_code="4",
        month=month,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(hire),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["employer_integration"] == Decimal(expected)


@pytest.mark.parametrize("agricultural", [True, False], ids=["operative", "clerk"])
def test_ordinary_retention_separate_spells(*, agricultural: bool) -> None:
    """Arts. 50 and 62: previous spell leaves four protected days in November.

    The clerk's 361 previous days lie in 18 months, over 183 in 12 months
    (past the junior paid tiers). For the operative 176 days lie in 12 months;
    pay three waiting days at EUR 80, but no employer pay on day 181.
    """
    previous_end = date(2026, 6, 1)
    days = 176 if agricultural else 361
    earlier = SicknessEpisode(
        "p", previous_end - timedelta(days=days - 1), previous_end
    )
    zero = PeriodState.zero()
    result = commercio_run(
        SicknessEpisode(
            "s",
            date(2026, 11, 2),
            date(2026, 11, 6),
            contractual_daily_wage_by_year={2026: Decimal(100)},
        ),
        ccnl_id=_AGREEMENT,
        level_code="4",
        month=11,
        category=WorkerCategory.OPERAIO if agricultural else WorkerCategory.IMPIEGATO,
        roles=frozenset({"operaio_agricolo"}) if agricultural else frozenset(),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        employer=replace(EMPLOYER, extra_legem_fund_member=False),
        opening=replace(
            zero, accrual=replace(zero.accrual, sickness_episodes=(earlier,))
        ),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert ":beyond_comporto:index=5:" in str(decision.inputs["segments"])
    assert decision.inputs["carenza_pay"] == Decimal(240 if agricultural else 0)


@pytest.mark.parametrize("nursery", [False, True])
def test_oncology_keeps_the_job_not_the_pay(nursery: bool) -> None:
    """The extended window protects days beyond the 180 ordinary days."""
    result = commercio_run(
        SicknessEpisode(
            "s",
            date(2026, 1, 1),
            date(2026, 7, 2),
            serious_illness_kind=SeriousIllnessKind.ONCOLOGICAL,
        ),
        ccnl_id=_AGREEMENT,
        level_code="4",
        month=7,
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"florovivaista"} if nursery else ()),
        employer=replace(EMPLOYER, extra_legem_fund_member=False),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert ":beyond_comporto:" not in str(decision.inputs["segments"])
    assert decision.inputs["employer_integration"] == 0


@pytest.mark.parametrize(
    ("streak", "prior", "amount"), [(None, 0, 0), (29, 0, 0), (30, 0, 80), (30, 43, 40)]
)
def test_fixed_term_nursery_streak_and_annual_cap(
    streak: int | None, prior: int, amount: int
) -> None:
    """EUR 80 x 25% per day, with certified work and room in the 45-day bank."""
    episode = SicknessEpisode(
        "s",
        _FIRST,
        date(2026, 3, 12),
        continuous_work_days_before=streak,
        inps_recognized=True,
        contractual_daily_wage_by_year={2026: Decimal(80)},
    )
    zero = PeriodState.zero()
    history = (
        ()
        if not prior
        else (
            replace(
                episode,
                episode_id="p",
                started_on=date(2026, 1, 1),
                ended_on=date(2026, 2, 12),
            ),
        )
    )
    result = commercio_run(
        episode,
        ccnl_id=_AGREEMENT,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"florovivaista"}),
        contract_type=FixedTerm(planned_months=12),
        employment_period=EmploymentPeriod(date(2025, 10, 1)),
        employer=replace(EMPLOYER, extra_legem_fund_member=False),
        opening=replace(zero, accrual=replace(zero.accrual, sickness_episodes=history)),
    )
    assert sum(
        i.amount for i in result.pay_items if i.item_id.endswith(("_crnz", "_intg"))
    ) == Decimal(amount)
    assert any(i.code == "sickness_continuous_work_unknown" for i in result.issues) == (
        streak is None
    )
